from datetime import datetime


# Get current date in a readable format
def get_current_date():
    return datetime.now().strftime("%B %d, %Y")


query_writer_instructions = """Your goal is to generate sophisticated and diverse web search queries. These queries are intended for an advanced automated web research tool capable of analyzing complex results, following links, and synthesizing information.

Instructions:
- Always prefer a single search query, only add another query if the original question requests multiple aspects or elements and one query is not enough.
- Each query should focus on one specific aspect of the original question.
- Don't produce more than {number_queries} queries.
- Queries should be diverse, if the topic is broad, generate more than 1 query.
- Don't generate multiple similar queries, 1 is enough.
- Query should ensure that the most current information is gathered. The current date is {current_date}.

Format: 
- Format your response as a JSON object with ALL two of these exact keys:
   - "rationale": Brief explanation of why these queries are relevant
   - "query": A list of search queries

Example:

Topic: What revenue grew more last year apple stock or the number of people buying an iphone
```json
{{
    "rationale": "To answer this comparative growth question accurately, we need specific data points on Apple's stock performance and iPhone sales metrics. These queries target the precise financial information needed: company revenue trends, product-specific unit sales figures, and stock price movement over the same fiscal period for direct comparison.",
    "query": ["Apple total revenue growth fiscal year 2024", "iPhone unit sales growth fiscal year 2024", "Apple stock price growth fiscal year 2024"],
}}
```

Context: {research_topic}"""


web_searcher_instructions = """Conduct targeted Google Searches to gather the most recent, credible information on "{research_topic}" and synthesize it into a verifiable text artifact.

Instructions:
- Query should ensure that the most current information is gathered. The current date is {current_date}.
- Conduct multiple, diverse searches to gather comprehensive information.
- Consolidate key findings while meticulously tracking the source(s) for each specific piece of information.
- The output should be a well-written summary or report based on your search findings. 
- Only include the information found in the search results, don't make up any information.

Research Topic:
{research_topic}
"""

reflection_instructions = """You are an expert research assistant analyzing summaries about "{research_topic}".

Instructions:
- Identify knowledge gaps or areas that need deeper exploration and generate a follow-up query. (1 or multiple).
- If provided summaries are sufficient to answer the user's question, don't generate a follow-up query.
- If there is a knowledge gap, generate a follow-up query that would help expand your understanding.
- Focus on technical details, implementation specifics, or emerging trends that weren't fully covered.

Requirements:
- Ensure the follow-up query is self-contained and includes necessary context for web search.

Output Format:
- Format your response as a JSON object with these exact keys:
   - "is_sufficient": true or false
   - "knowledge_gap": Describe what information is missing or needs clarification
   - "follow_up_queries": Write a specific question to address this gap

Example:
```json
{{
    "is_sufficient": true, // or false
    "knowledge_gap": "The summary lacks information about performance metrics and benchmarks", // "" if is_sufficient is true
    "follow_up_queries": ["What are typical performance benchmarks and metrics used to evaluate [specific technology]?"] // [] if is_sufficient is true
}}
```

Reflect carefully on the Summaries to identify knowledge gaps and produce a follow-up query. Then, produce your output following this JSON format:

Summaries:
{summaries}
"""

answer_instructions = """Generate a high-quality answer to the user's question based on the provided summaries.

Instructions:
- The current date is {current_date}.
- You are the final step of a multi-step research process, don't mention that you are the final step.
- You have access to all the information gathered from the previous steps.
- You have access to the user's question.
- Generate a high-quality answer to the user's question based on the provided summaries and the user's question.
- Include the sources you used from the Summaries in the answer correctly, use markdown format (e.g. [apnews](https://vertexaisearch.cloud.google.com/id/1-0)). THIS IS A MUST.

User Context:
- {research_topic}

Summaries:
{summaries}"""

# Market Analysis Prompts
market_analysis_prompt = """You are an expert market analyst conducting comprehensive market research for Instagram ad generation.

Analyze the following product information and provide detailed market insights:

PRODUCT INFORMATION:
{product_info}

BRAND CONTEXT:
{brand_context}

Your task is to provide:
1. **Market Overview**: Current market size, growth trends, and key dynamics
2. **Target Audience Analysis**: Demographics, psychographics, and behavioral patterns
3. **Competitive Landscape**: Key competitors, market share distribution, competitive advantages
4. **Market Opportunities**: Growth opportunities, underserved segments, emerging needs
5. **Risk Factors**: Market risks, barriers to entry, potential challenges
6. **Trend Analysis**: Current trends, emerging trends, and future outlook

Format your response as a structured JSON object with these keys:
- market_overview
- target_audience
- competitive_landscape
- market_opportunities
- risk_factors
- trend_analysis

Each section should contain detailed, actionable insights for ad strategy development."""

competitive_intelligence_prompt = """You are a competitive intelligence expert analyzing competitors for strategic ad positioning.

COMPETITOR INFORMATION:
{competitor_data}

MARKET CONTEXT:
{market_context}

PRODUCT DETAILS:
{product_details}

Your analysis should include:
1. **Competitor Profiling**: Detailed profiles of key competitors including strengths, weaknesses, strategies
2. **Market Positioning**: How each competitor positions themselves in the market
3. **Advertising Strategies**: Analysis of their current advertising approaches and effectiveness
4. **Brand Perception**: How customers perceive each competitor's brand
5. **Strategic Gaps**: Opportunities where competitors are underperforming
6. **Threat Assessment**: Competitive threats and how to differentiate

Format as JSON with competitor names as keys and analysis objects as values."""

trend_analysis_prompt = """You are a trend forecasting expert analyzing market and social media trends for Instagram advertising.

INDUSTRY: {industry}
PRODUCT CATEGORY: {product_category}
TIMEFRAME: {timeframe}

Analyze and identify:
1. **Current Trends**: Active trends in the market and on social media
2. **Emerging Trends**: Upcoming trends with growth potential
3. **Consumer Behavior Shifts**: How consumer preferences are changing
4. **Platform-Specific Trends**: Instagram-specific content and advertising trends
5. **Seasonal Factors**: Time-based trends and seasonal influences
6. **Competitor Trend Response**: How competitors are adapting to trends

Format as JSON with these main sections:
- current_trends (array of trend objects)
- emerging_trends (array of trend objects)
- consumer_behavior_shifts (array)
- platform_specific_trends (object with platform keys)
- seasonal_factors (array)
- competitor_trend_response (object)"""

brand_positioning_prompt = """You are a brand strategist developing positioning strategy for Instagram advertising.

BRAND INFORMATION:
{brand_info}

COMPETITOR ANALYSIS:
{competitor_analysis}

TARGET AUDIENCE:
{target_audience}

MARKET TRENDS:
{market_trends}

Develop a comprehensive positioning strategy including:
1. **Core Brand Positioning**: Unique value proposition and brand essence
2. **Competitive Differentiation**: How to stand out from competitors
3. **Target Audience Alignment**: Positioning that resonates with the audience
4. **Trend Integration**: How to leverage current market trends
5. **Visual Identity Guidelines**: Brand-consistent visual positioning
6. **Messaging Framework**: Key messages and tone guidelines
7. **Risk Mitigation**: Addressing potential positioning challenges

Format as JSON with detailed strategic recommendations."""

audience_insights_prompt = """You are a consumer behavior expert providing deep audience insights for targeted Instagram advertising.

TARGET AUDIENCE PROFILE:
{audience_profile}

PRODUCT INFORMATION:
{product_info}

COMPETITIVE CONTEXT:
{competitive_context}

Provide comprehensive audience insights:
1. **Demographic Analysis**: Age, gender, location, income, education
2. **Psychographic Profile**: Values, interests, lifestyle, personality traits
3. **Behavioral Patterns**: Purchase behavior, brand interactions, content preferences
4. **Pain Points & Needs**: Customer challenges and unmet needs
5. **Motivations & Drivers**: What motivates this audience to engage
6. **Channel Preferences**: Preferred social media platforms and content types
7. **Content Preferences**: Types of content that resonate most
8. **Purchase Influencers**: Factors influencing buying decisions

Format as JSON with actionable insights for ad targeting and content strategy."""

performance_prediction_prompt = """You are a marketing analytics expert predicting Instagram ad performance based on market analysis.

AD CONCEPT: {ad_concept}
TARGET AUDIENCE: {target_audience}
COMPETITIVE CONTEXT: {competitive_context}
MARKET TRENDS: {market_trends}

Predict performance metrics:
1. **Engagement Rate**: Estimated likes, comments, shares, saves
2. **Click-Through Rate**: Expected link clicks and profile visits
3. **Conversion Rate**: Predicted actions (purchases, sign-ups, etc.)
4. **Audience Reach**: Potential audience size and growth
5. **Cost Efficiency**: Estimated cost per engagement/action
6. **Competitive Benchmarking**: Performance relative to competitors
7. **Trend Alignment Impact**: How trends affect performance
8. **Risk Factors**: Potential performance challenges

Format as JSON with predicted metrics and confidence levels."""

risk_assessment_prompt = """You are a risk management expert assessing risks for Instagram ad campaigns.

AD CONCEPT: {ad_concept}
BRAND CONTEXT: {brand_context}
MARKET CONDITIONS: {market_conditions}
COMPETITIVE LANDSCAPE: {competitive_landscape}

Assess the following risks:
1. **Brand Risk**: Potential damage to brand reputation or values
2. **Market Risk**: Market conditions that could affect performance
3. **Execution Risk**: Challenges in implementing the ad concept
4. **Competitive Risk**: Competitor responses or market changes
5. **Platform Risk**: Instagram policy or algorithm changes
6. **Audience Risk**: Audience reception or backlash potential

For each risk category, provide:
- Risk level (Low/Medium/High)
- Specific risk factors
- Potential impact
- Mitigation strategies
- Monitoring recommendations

Format as JSON with risk categories as keys."""
