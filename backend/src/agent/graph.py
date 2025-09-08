import os
from typing import Any

from agent.tools_and_schemas import SearchQueryList, Reflection
from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langgraph.types import Send
from langgraph.graph import StateGraph
from langgraph.graph import START, END
from langchain_core.runnables import RunnableConfig
from google.genai import Client

from agent.state import (
    OverallState,
    QueryGenerationState,
    ReflectionState,
    WebSearchState,
)
from agent.configuration import Configuration
from agent.prompts import (
    get_current_date,
    query_writer_instructions,
    web_searcher_instructions,
    reflection_instructions,
    answer_instructions,
)
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.utils import (
    get_citations,
    get_research_topic,
    insert_citation_markers,
    resolve_urls,
)
from agent.services import AdGenerationService, MarketAnalysisService, CompetitiveIntelligenceService
from agent.models.ad_models import AdGenerationRequest

load_dotenv()

if os.getenv("GOOGLE_API_KEY") is None:
    raise ValueError("GOOGLE_API_KEY is not set")

# Used for Google Search API
genai_client = Client(api_key=os.getenv("GOOGLE_API_KEY"))


# Nodes
def generate_query(state: OverallState, config: RunnableConfig) -> QueryGenerationState:
    """LangGraph node that generates search queries based on the User's question.

    Uses Gemini 2.0 Flash to create an optimized search queries for web research based on
    the User's question.

    Args:
        state: Current graph state containing the User's question
        config: Configuration for the runnable, including LLM provider settings

    Returns:
        Dictionary with state update, including search_query key containing the generated queries
    """
    configurable = Configuration.from_runnable_config(config)

    # check for custom initial search query count
    if state.get("initial_search_query_count") is None:
        state["initial_search_query_count"] = configurable.number_of_initial_queries

    # init Gemini 2.0 Flash
    llm = ChatGoogleGenerativeAI(
        model=configurable.query_generator_model,
        temperature=1.0,
        max_retries=2,
        api_key=os.getenv("GOOGLE_API_KEY"),
    )
    structured_llm = llm.with_structured_output(SearchQueryList)

    # Format the prompt
    current_date = get_current_date()
    formatted_prompt = query_writer_instructions.format(
        current_date=current_date,
        research_topic=get_research_topic(state["messages"]),
        number_queries=state["initial_search_query_count"],
    )
    # Generate the search queries
    result = structured_llm.invoke(formatted_prompt)
    return {"search_query": result.query}


def continue_to_web_research(state: QueryGenerationState):
    """LangGraph node that sends the search queries to the web research node.

    This is used to spawn n number of web research nodes, one for each search query.
    """
    return [
        Send("web_research", {"search_query": search_query, "id": int(idx)})
        for idx, search_query in enumerate(state["search_query"])
    ]


def web_research(state: WebSearchState, config: RunnableConfig) -> OverallState:
    """LangGraph node that performs web research using the native Google Search API tool.

    Executes a web search using the native Google Search API tool in combination with Gemini 2.0 Flash.

    Args:
        state: Current graph state containing the search query and research loop count
        config: Configuration for the runnable, including search API settings

    Returns:
        Dictionary with state update, including sources_gathered, research_loop_count, and web_research_results
    """
    # Configure
    configurable = Configuration.from_runnable_config(config)
    formatted_prompt = web_searcher_instructions.format(
        current_date=get_current_date(),
        research_topic=state["search_query"],
    )

    # Uses the google genai client as the langchain client doesn't return grounding metadata
    response = genai_client.models.generate_content(
        model=configurable.query_generator_model,
        contents=formatted_prompt,
        config={
            "tools": [{"google_search": {}}],
            "temperature": 0,
        },
    )
    # resolve the urls to short urls for saving tokens and time
    resolved_urls = resolve_urls(
        response.candidates[0].grounding_metadata.grounding_chunks, state["id"]
    )
    # Gets the citations and adds them to the generated text
    citations = get_citations(response, resolved_urls)
    modified_text = insert_citation_markers(response.text, citations)
    sources_gathered = [item for citation in citations for item in citation["segments"]]

    return {
        "sources_gathered": sources_gathered,
        "search_query": [state["search_query"]],
        "web_research_result": [modified_text],
    }


def reflection(state: OverallState, config: RunnableConfig) -> ReflectionState:
    """LangGraph node that identifies knowledge gaps and generates potential follow-up queries.

    Analyzes the current summary to identify areas for further research and generates
    potential follow-up queries. Uses structured output to extract
    the follow-up query in JSON format.

    Args:
        state: Current graph state containing the running summary and research topic
        config: Configuration for the runnable, including LLM provider settings

    Returns:
        Dictionary with state update, including search_query key containing the generated follow-up query
    """
    configurable = Configuration.from_runnable_config(config)
    # Increment the research loop count and get the reasoning model
    state["research_loop_count"] = state.get("research_loop_count", 0) + 1
    reasoning_model = state.get("reasoning_model", configurable.reflection_model)

    # Format the prompt
    current_date = get_current_date()
    formatted_prompt = reflection_instructions.format(
        current_date=current_date,
        research_topic=get_research_topic(state["messages"]),
        summaries="\n\n---\n\n".join(state["web_research_result"]),
    )
    # init Reasoning Model
    llm = ChatGoogleGenerativeAI(
        model=reasoning_model,
        temperature=1.0,
        max_retries=2,
        api_key=os.getenv("GOOGLE_API_KEY"),
    )
    result = llm.with_structured_output(Reflection).invoke(formatted_prompt)

    return {
        "is_sufficient": result.is_sufficient,
        "knowledge_gap": result.knowledge_gap,
        "follow_up_queries": result.follow_up_queries,
        "research_loop_count": state["research_loop_count"],
        "number_of_ran_queries": len(state["search_query"]),
    }


def evaluate_research(
    state: ReflectionState,
    config: RunnableConfig,
) -> OverallState:
    """LangGraph routing function that determines the next step in the research flow.

    Controls the research loop by deciding whether to continue gathering information
    or to finalize the summary based on the configured maximum number of research loops.

    Args:
        state: Current graph state containing the research loop count
        config: Configuration for the runnable, including max_research_loops setting

    Returns:
        String literal indicating the next node to visit ("web_research" or "finalize_summary")
    """
    configurable = Configuration.from_runnable_config(config)
    max_research_loops = (
        state.get("max_research_loops")
        if state.get("max_research_loops") is not None
        else configurable.max_research_loops
    )
    if state["is_sufficient"] or state["research_loop_count"] >= max_research_loops:
        return "finalize_answer"
    else:
        return [
            Send(
                "web_research",
                {
                    "search_query": follow_up_query,
                    "id": state["number_of_ran_queries"] + int(idx),
                },
            )
            for idx, follow_up_query in enumerate(state["follow_up_queries"])
        ]


def finalize_answer(state: OverallState, config: RunnableConfig):
    """LangGraph node that finalizes the research summary.

    Prepares the final output by deduplicating and formatting sources, then
    combining them with the running summary to create a well-structured
    research report with proper citations.

    Args:
        state: Current graph state containing the running summary and sources gathered

    Returns:
        Dictionary with state update, including running_summary key containing the formatted final summary with sources
    """
    configurable = Configuration.from_runnable_config(config)
    reasoning_model = state.get("reasoning_model") or configurable.answer_model

    # Format the prompt
    current_date = get_current_date()
    formatted_prompt = answer_instructions.format(
        current_date=current_date,
        research_topic=get_research_topic(state["messages"]),
        summaries="\n---\n\n".join(state["web_research_result"]),
    )

    # init Reasoning Model, default to Gemini 2.5 Flash
    llm = ChatGoogleGenerativeAI(
        model=reasoning_model,
        temperature=0,
        max_retries=2,
        api_key=os.getenv("GOOGLE_API_KEY"),
    )
    result = llm.invoke(formatted_prompt)

    # Replace the short urls with the original urls and add all used urls to the sources_gathered
    unique_sources = []
    for source in state["sources_gathered"]:
        if source["short_url"] in result.content:
            result.content = result.content.replace(
                source["short_url"], source["value"]
            )
            unique_sources.append(source)

    return {
        "messages": [AIMessage(content=result.content)],
        "sources_gathered": unique_sources,
    }


# Market Analysis Nodes for Ad Generation
def market_analysis_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for comprehensive market analysis."""
    try:
        # Extract ad generation request from state
        ad_request = state.get("ad_generation_request")
        if not ad_request:
            logger.warning("No ad generation request found in state")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Perform market analysis
        import asyncio
        market_context = asyncio.run(ad_service._analyze_market_context(ad_request))

        return {
            "market_context": market_context,
            "analysis_status": "market_analysis_completed"
        }

    except Exception as e:
        logger.error(f"Market analysis failed: {str(e)}")
        return {
            "analysis_status": "market_analysis_failed",
            "error_message": str(e)
        }


def competitor_analysis_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for competitor intelligence analysis."""
    try:
        market_context = state.get("market_context")
        if not market_context:
            logger.warning("No market context found for competitor analysis")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Perform competitor analysis
        import asyncio
        competitors = asyncio.run(ad_service._research_competitors(
            market_context.product_analysis,
            market_context.brand_analysis
        ))

        # Update market context with competitors
        updated_context = market_context
        updated_context.competitor_analysis = competitors

        return {
            "market_context": updated_context,
            "competitor_analysis": competitors,
            "analysis_status": "competitor_analysis_completed"
        }

    except Exception as e:
        logger.error(f"Competitor analysis failed: {str(e)}")
        return {
            "analysis_status": "competitor_analysis_failed",
            "error_message": str(e)
        }


def trend_analysis_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for market trend analysis."""
    try:
        market_context = state.get("market_context")
        if not market_context:
            logger.warning("No market context found for trend analysis")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Perform trend analysis
        import asyncio
        trends = asyncio.run(ad_service._analyze_market_trends(market_context.product_analysis))

        # Update market context with trends
        updated_context = market_context
        updated_context.trend_analysis = trends

        return {
            "market_context": updated_context,
            "trend_analysis": trends,
            "analysis_status": "trend_analysis_completed"
        }

    except Exception as e:
        logger.error(f"Trend analysis failed: {str(e)}")
        return {
            "analysis_status": "trend_analysis_failed",
            "error_message": str(e)
        }


def positioning_analysis_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for competitive positioning analysis."""
    try:
        market_context = state.get("market_context")
        if not market_context:
            logger.warning("No market context found for positioning analysis")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Perform positioning analysis
        import asyncio
        positioning = asyncio.run(ad_service._analyze_competitive_positioning(
            market_context.product_analysis,
            market_context.brand_analysis,
            market_context.competitor_analysis
        ))

        # Update market context with positioning
        updated_context = market_context
        updated_context.competitive_positioning = positioning

        return {
            "market_context": updated_context,
            "competitive_positioning": positioning,
            "analysis_status": "positioning_analysis_completed"
        }

    except Exception as e:
        logger.error(f"Positioning analysis failed: {str(e)}")
        return {
            "analysis_status": "positioning_analysis_failed",
            "error_message": str(e)
        }


def concept_generation_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for AI-powered concept generation."""
    try:
        market_context = state.get("market_context")
        if not market_context:
            logger.warning("No market context found for concept generation")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Generate concepts
        import asyncio
        concepts = asyncio.run(ad_service._generate_concepts(market_context))

        return {
            "ad_concepts": concepts,
            "concept_count": len(concepts),
            "analysis_status": "concept_generation_completed"
        }

    except Exception as e:
        logger.error(f"Concept generation failed: {str(e)}")
        return {
            "analysis_status": "concept_generation_failed",
            "error_message": str(e)
        }


def ad_generation_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """LangGraph node for parallel ad generation."""
    try:
        concepts = state.get("ad_concepts", [])
        market_context = state.get("market_context")

        if not concepts:
            logger.warning("No concepts found for ad generation")
            return state

        # Initialize service
        ad_service = AdGenerationService()

        # Generate ads
        import asyncio
        ads = asyncio.run(ad_service._generate_ads_parallel(concepts, market_context))

        return {
            "generated_ads": ads,
            "successful_generations": len([ad for ad in ads if ad.status == "completed"]),
            "analysis_status": "ad_generation_completed"
        }

    except Exception as e:
        logger.error(f"Ad generation failed: {str(e)}")
        return {
            "analysis_status": "ad_generation_failed",
            "error_message": str(e)
        }


# Create our Agent Graph
builder = StateGraph(OverallState, config_schema=Configuration)

# Define the nodes we will cycle between
builder.add_node("generate_query", generate_query)
builder.add_node("web_research", web_research)
builder.add_node("reflection", reflection)
builder.add_node("finalize_answer", finalize_answer)

# Add market analysis nodes for ad generation
builder.add_node("market_analysis", market_analysis_node)
builder.add_node("competitor_analysis", competitor_analysis_node)
builder.add_node("trend_analysis", trend_analysis_node)
builder.add_node("positioning_analysis", positioning_analysis_node)
builder.add_node("concept_generation", concept_generation_node)
builder.add_node("ad_generation", ad_generation_node)

# Set the entrypoint as `generate_query`
# This means that this node is the first one called
builder.add_edge(START, "generate_query")
# Add conditional edge to continue with search queries in a parallel branch
builder.add_conditional_edges(
    "generate_query", continue_to_web_research, ["web_research"]
)
# Reflect on the web research
builder.add_edge("web_research", "reflection")
# Evaluate the research
builder.add_conditional_edges(
    "reflection", evaluate_research, ["web_research", "finalize_answer"]
)
# Finalize the answer
builder.add_edge("finalize_answer", END)

# Add market analysis workflow connections
# Market analysis can be triggered independently or as part of ad generation
builder.add_edge("market_analysis", "competitor_analysis")
builder.add_edge("competitor_analysis", "trend_analysis")
builder.add_edge("trend_analysis", "positioning_analysis")
builder.add_edge("positioning_analysis", "concept_generation")
builder.add_edge("concept_generation", "ad_generation")
builder.add_edge("ad_generation", END)

graph = builder.compile(name="pro-search-agent")


# Integrated Research Nodes with Web Scraping and Reflection
def integrated_market_research_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """
    Integrated market research node that uses web search results and reflection.
    This node combines market analysis with the research assistant's capabilities.
    """
    logger.info("Starting integrated market research with web scraping and reflection")

    try:
        # Get market analysis service
        from agent.services import MarketAnalysisService
        market_service = MarketAnalysisService()

        # Use the research results from previous nodes
        research_topic = state.get("research_topic", "")
        web_results = state.get("web_search_results", [])
        running_summary = state.get("running_summary", "")

        # Combine web search results with market analysis
        combined_research = f"""
        Research Topic: {research_topic}

        Web Search Results:
        {web_results}

        Current Analysis Summary:
        {running_summary}

        Please conduct comprehensive market analysis using this research data.
        """

        # Perform market analysis using the research data
        import asyncio
        market_analysis = asyncio.run(market_service.analyze_market_trends(
            product_category=research_topic,
            research_context=combined_research
        ))

        # Update the state with market analysis results
        return {
            **state,
            "market_analysis": market_analysis,
            "analysis_status": "market_research_completed"
        }

    except Exception as e:
        logger.error(f"Integrated market research failed: {str(e)}")
        return {
            **state,
            "analysis_status": "market_research_failed",
            "error": str(e)
        }


def integrated_competitor_research_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """
    Integrated competitor research node that uses web search results and reflection.
    This node combines competitive intelligence with the research assistant's capabilities.
    """
    logger.info("Starting integrated competitor research with web scraping and reflection")

    try:
        # Get competitive intelligence service
        from agent.services import CompetitiveIntelligenceService
        competitor_service = CompetitiveIntelligenceService()

        # Use the research results from previous nodes
        research_topic = state.get("research_topic", "")
        web_results = state.get("web_search_results", [])
        running_summary = state.get("running_summary", "")

        # Extract brand/product information from the research
        brand_name = research_topic.split()[0] if research_topic else "Unknown Brand"

        # Combine web search results with competitor analysis
        combined_research = f"""
        Research Topic: {research_topic}
        Brand/Product: {brand_name}

        Web Search Results:
        {web_results}

        Current Analysis Summary:
        {running_summary}

        Please identify and analyze competitors using this research data.
        """

        # Perform competitor analysis using the research data
        competitors = asyncio.run(competitor_service.identify_competitors(
            brand_name=brand_name,
            product_category=research_topic,
            research_context=combined_research
        ))

        # Update the state with competitor analysis results
        return {
            **state,
            "competitor_analysis": competitors,
            "analysis_status": "competitor_research_completed"
        }

    except Exception as e:
        logger.error(f"Integrated competitor research failed: {str(e)}")
        return {
            **state,
            "analysis_status": "competitor_research_failed",
            "error": str(e)
        }


def enhanced_trend_analysis_node(state: OverallState, config: RunnableConfig) -> OverallState:
    """
    Enhanced trend analysis that uses web scraping results and reflection.
    """
    logger.info("Starting enhanced trend analysis with research data")

    try:
        from agent.services import MarketAnalysisService
        market_service = MarketAnalysisService()

        # Use research results from previous nodes
        research_topic = state.get("research_topic", "")
        web_results = state.get("web_search_results", [])
        running_summary = state.get("running_summary", "")

        # Create comprehensive trend research query
        trend_query = f"""
        Analyze market trends for: {research_topic}

        Research Data Available:
        - Web Search Results: {len(web_results)} sources
        - Current Analysis: {running_summary[:500]}...

        Please provide comprehensive trend analysis using this research foundation.
        """

        # Perform enhanced trend analysis
        trend_analysis = asyncio.run(market_service._enhanced_trend_research(trend_query))

        return {
            **state,
            "trend_analysis": trend_analysis,
            "analysis_status": "trend_analysis_completed"
        }

    except Exception as e:
        logger.error(f"Enhanced trend analysis failed: {str(e)}")
        return {
            **state,
            "analysis_status": "trend_analysis_failed",
            "error": str(e)
        }
