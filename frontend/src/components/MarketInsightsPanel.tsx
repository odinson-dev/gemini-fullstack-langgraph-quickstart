import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import {
  ChevronDown,
  ChevronRight,
  TrendingUp,
  Users,
  Target,
  BarChart3,
  Award,
  AlertTriangle,
  CheckCircle,
  Lightbulb,
  Building,
  PieChart,
  Zap
} from "lucide-react";

// Types based on backend models
interface ProductAnalysis {
  product_name: string;
  category: string;
  key_features: string[];
  target_audience: string;
  price_positioning: string;
  unique_selling_points: string[];
  visual_characteristics: Record<string, any>;
  market_opportunity: string;
}

interface BrandAnalysis {
  brand_name: string;
  industry: string;
  brand_personality: string[];
  target_audience: string;
  competitors: string[];
  brand_values: string[];
  visual_identity: Record<string, any>;
  brand_positioning: string;
}

interface CompetitorAnalysis {
  competitor_name: string;
  website_url: string;
  market_share: number;
  strengths: string[];
  weaknesses: string[];
  ad_strategies: string[];
  brand_positioning: string;
  target_audience: string;
}

interface TrendData {
  trend: string;
  impact: string;
  duration: string;
  description?: string;
}

interface TrendAnalysis {
  current_trends: TrendData[];
  emerging_trends: TrendData[];
  seasonal_factors: string[];
  platform_specific_trends: Record<string, string[]>;
  consumer_behavior_shifts: string[];
}

interface CompetitivePositioning {
  strengths: string[];
  weaknesses: string[];
  opportunities: string[];
  threats: string[];
  unique_value_proposition: string;
  competitive_advantages: string[];
  market_position: string;
  recommended_positioning: string;
}

interface MarketInsights {
  product_analysis?: ProductAnalysis;
  brand_analysis?: BrandAnalysis;
  competitor_analysis?: CompetitorAnalysis[];
  trend_analysis?: TrendAnalysis;
  competitive_positioning?: CompetitivePositioning;
}

interface MarketInsightsPanelProps {
  insights?: MarketInsights | null;
  isLoading?: boolean;
}

export const MarketInsightsPanel: React.FC<MarketInsightsPanelProps> = ({
  insights,
  isLoading = false
}) => {
  // Early return if no insights available
  if (!insights) {
    return (
      <Card className="w-full">
        <CardContent className="flex flex-col items-center justify-center py-12">
          <BarChart3 className="h-12 w-12 text-neutral-400 mb-4" />
          <h3 className="text-lg font-semibold text-neutral-600 mb-2">Market Insights</h3>
          <p className="text-neutral-500 text-center text-sm">
            Insights will appear here after ad generation
          </p>
        </CardContent>
      </Card>
    );
  }

  const [expandedSections, setExpandedSections] = useState<Record<string, boolean>>({
    product: true,
    brand: false,
    competitors: false,
    trends: false,
    positioning: false
  });

  const toggleSection = (section: string) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  if (isLoading) {
    return (
      <Card className="w-full">
        <CardContent className="flex items-center justify-center py-12">
          <div className="text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto mb-4"></div>
            <p className="text-neutral-600">Analyzing market insights...</p>
          </div>
        </CardContent>
      </Card>
    );
  }

  const hasInsights = insights && Object.values(insights).some(value => {
    if (!value) return false;
    if (Array.isArray(value)) return value.length > 0;
    if (typeof value === 'object') return Object.keys(value).length > 0;
    return Boolean(value);
  });

  if (!hasInsights) {
    return (
      <Card className="w-full">
        <CardContent className="flex flex-col items-center justify-center py-12">
          <BarChart3 className="h-12 w-12 text-neutral-400 mb-4" />
          <h3 className="text-lg font-semibold text-neutral-600 mb-2">No Market Insights Yet</h3>
          <p className="text-neutral-500 text-center">
            Market analysis will appear here after generating ads.
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="w-full space-y-4">
      {/* Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-blue-100 rounded-lg">
                <Target className="h-5 w-5 text-blue-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-neutral-600">Market Opportunity</p>
                <p className="text-lg font-bold text-blue-600">
                  {insights.product_analysis?.market_opportunity || 'Analyzing...'}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-green-100 rounded-lg">
                <Users className="h-5 w-5 text-green-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-neutral-600">Target Audience</p>
                <p className="text-lg font-bold text-green-600">
                  {insights.product_analysis?.target_audience || insights.brand_analysis?.target_audience || 'Analyzing...'}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center gap-3">
              <div className="p-2 bg-purple-100 rounded-lg">
                <TrendingUp className="h-5 w-5 text-purple-600" />
              </div>
              <div>
                <p className="text-sm font-medium text-neutral-600">Active Trends</p>
                <p className="text-lg font-bold text-purple-600">
                  {insights.trend_analysis?.current_trends?.length || 0}
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Detailed Insights Sections */}
      <div className="space-y-4">
        {/* Product Analysis */}
        {insights.product_analysis && (
          <Collapsible
            open={expandedSections.product}
            onOpenChange={() => toggleSection('product')}
          >
            <Card>
              <CollapsibleTrigger asChild>
                <CardHeader className="cursor-pointer hover:bg-neutral-50">
                  <CardTitle className="flex items-center gap-2">
                    {expandedSections.product ?
                      <ChevronDown className="h-5 w-5" /> :
                      <ChevronRight className="h-5 w-5" />
                    }
                    <Target className="h-5 w-5 text-blue-600" />
                    Product Analysis
                  </CardTitle>
                </CardHeader>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <CardContent className="space-y-4">
                  <ProductAnalysisSection analysis={insights.product_analysis} />
                </CardContent>
              </CollapsibleContent>
            </Card>
          </Collapsible>
        )}

        {/* Brand Analysis */}
        {insights.brand_analysis && (
          <Collapsible
            open={expandedSections.brand}
            onOpenChange={() => toggleSection('brand')}
          >
            <Card>
              <CollapsibleTrigger asChild>
                <CardHeader className="cursor-pointer hover:bg-neutral-50">
                  <CardTitle className="flex items-center gap-2">
                    {expandedSections.brand ?
                      <ChevronDown className="h-5 w-5" /> :
                      <ChevronRight className="h-5 w-5" />
                    }
                    <Building className="h-5 w-5 text-green-600" />
                    Brand Analysis
                  </CardTitle>
                </CardHeader>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <CardContent className="space-y-4">
                  <BrandAnalysisSection analysis={insights.brand_analysis} />
                </CardContent>
              </CollapsibleContent>
            </Card>
          </Collapsible>
        )}

        {/* Competitor Analysis */}
        {insights.competitor_analysis && insights.competitor_analysis.length > 0 && (
          <Collapsible
            open={expandedSections.competitors}
            onOpenChange={() => toggleSection('competitors')}
          >
            <Card>
              <CollapsibleTrigger asChild>
                <CardHeader className="cursor-pointer hover:bg-neutral-50">
                  <CardTitle className="flex items-center gap-2">
                    {expandedSections.competitors ?
                      <ChevronDown className="h-5 w-5" /> :
                      <ChevronRight className="h-5 w-5" />
                    }
                    <Award className="h-5 w-5 text-orange-600" />
                    Competitor Analysis ({insights.competitor_analysis.length})
                  </CardTitle>
                </CardHeader>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <CardContent className="space-y-4">
                  <CompetitorAnalysisSection competitors={insights.competitor_analysis} />
                </CardContent>
              </CollapsibleContent>
            </Card>
          </Collapsible>
        )}

        {/* Trend Analysis */}
        {insights.trend_analysis && (
          <Collapsible
            open={expandedSections.trends}
            onOpenChange={() => toggleSection('trends')}
          >
            <Card>
              <CollapsibleTrigger asChild>
                <CardHeader className="cursor-pointer hover:bg-neutral-50">
                  <CardTitle className="flex items-center gap-2">
                    {expandedSections.trends ?
                      <ChevronDown className="h-5 w-5" /> :
                      <ChevronRight className="h-5 w-5" />
                    }
                    <TrendingUp className="h-5 w-5 text-purple-600" />
                    Market Trends
                  </CardTitle>
                </CardHeader>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <CardContent className="space-y-4">
                  <TrendAnalysisSection analysis={insights.trend_analysis} />
                </CardContent>
              </CollapsibleContent>
            </Card>
          </Collapsible>
        )}

        {/* Competitive Positioning */}
        {insights.competitive_positioning && (
          <Collapsible
            open={expandedSections.positioning}
            onOpenChange={() => toggleSection('positioning')}
          >
            <Card>
              <CollapsibleTrigger asChild>
                <CardHeader className="cursor-pointer hover:bg-neutral-50">
                  <CardTitle className="flex items-center gap-2">
                    {expandedSections.positioning ?
                      <ChevronDown className="h-5 w-5" /> :
                      <ChevronRight className="h-5 w-5" />
                    }
                    <PieChart className="h-5 w-5 text-red-600" />
                    Competitive Positioning
                  </CardTitle>
                </CardHeader>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <CardContent className="space-y-4">
                  <PositioningAnalysisSection positioning={insights.competitive_positioning} />
                </CardContent>
              </CollapsibleContent>
            </Card>
          </Collapsible>
        )}
      </div>
    </div>
  );
};

// Section Components
const ProductAnalysisSection: React.FC<{ analysis: ProductAnalysis }> = ({ analysis }) => (
  <div className="space-y-4">
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div>
        <h4 className="font-semibold mb-2">Product Details</h4>
        <div className="space-y-2">
          <p><span className="font-medium">Name:</span> {analysis.product_name}</p>
          <p><span className="font-medium">Category:</span> {analysis.category}</p>
          <p><span className="font-medium">Positioning:</span> {analysis.price_positioning}</p>
          <p><span className="font-medium">Target:</span> {analysis.target_audience}</p>
        </div>
      </div>
      <div>
        <h4 className="font-semibold mb-2">Key Features</h4>
        <div className="flex flex-wrap gap-2">
          {analysis.key_features.map((feature, index) => (
            <Badge key={index} variant="secondary">{feature}</Badge>
          ))}
        </div>
      </div>
    </div>

    <div>
      <h4 className="font-semibold mb-2">Unique Selling Points</h4>
      <div className="flex flex-wrap gap-2">
        {analysis.unique_selling_points.map((usp, index) => (
          <Badge key={index} variant="outline" className="bg-green-50 text-green-700">
            <CheckCircle className="h-3 w-3 mr-1" />
            {usp}
          </Badge>
        ))}
      </div>
    </div>
  </div>
);

const BrandAnalysisSection: React.FC<{ analysis: BrandAnalysis }> = ({ analysis }) => (
  <div className="space-y-4">
    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
      <div>
        <h4 className="font-semibold mb-2">Brand Profile</h4>
        <div className="space-y-2">
          <p><span className="font-medium">Name:</span> {analysis.brand_name}</p>
          <p><span className="font-medium">Industry:</span> {analysis.industry}</p>
          <p><span className="font-medium">Positioning:</span> {analysis.brand_positioning}</p>
          <p><span className="font-medium">Target:</span> {analysis.target_audience}</p>
        </div>
      </div>
      <div>
        <h4 className="font-semibold mb-2">Brand Personality</h4>
        <div className="flex flex-wrap gap-2">
          {analysis.brand_personality.map((trait, index) => (
            <Badge key={index} variant="secondary">{trait}</Badge>
          ))}
        </div>
      </div>
    </div>

    <div>
      <h4 className="font-semibold mb-2">Brand Values</h4>
      <div className="flex flex-wrap gap-2">
        {analysis.brand_values.map((value, index) => (
          <Badge key={index} variant="outline" className="bg-blue-50 text-blue-700">
            <Lightbulb className="h-3 w-3 mr-1" />
            {value}
          </Badge>
        ))}
      </div>
    </div>
  </div>
);

const CompetitorAnalysisSection: React.FC<{ competitors: CompetitorAnalysis[] }> = ({ competitors }) => (
  <div className="space-y-4">
    {competitors.map((competitor, index) => (
      <Card key={index} className="border-l-4 border-l-orange-400">
        <CardContent className="p-4">
          <div className="flex items-start justify-between mb-3">
            <div>
              <h4 className="font-semibold">{competitor.competitor_name}</h4>
              <p className="text-sm text-neutral-600">{competitor.website_url}</p>
            </div>
            <Badge variant="outline">
              {Math.round(competitor.market_share * 100)}% market share
            </Badge>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <h5 className="font-medium mb-2 text-green-700">Strengths</h5>
              <ul className="text-sm space-y-1">
                {competitor.strengths.map((strength, idx) => (
                  <li key={idx} className="flex items-center gap-2">
                    <CheckCircle className="h-3 w-3 text-green-500" />
                    {strength}
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <h5 className="font-medium mb-2 text-red-700">Weaknesses</h5>
              <ul className="text-sm space-y-1">
                {competitor.weaknesses.map((weakness, idx) => (
                  <li key={idx} className="flex items-center gap-2">
                    <AlertTriangle className="h-3 w-3 text-red-500" />
                    {weakness}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    ))}
  </div>
);

const TrendAnalysisSection: React.FC<{ analysis: TrendAnalysis }> = ({ analysis }) => (
  <div className="space-y-6">
    <div>
      <h4 className="font-semibold mb-3">Current Trends</h4>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {analysis.current_trends.map((trend, index) => (
          <Card key={index} className="border-l-4 border-l-blue-400">
            <CardContent className="p-3">
              <div className="flex items-start justify-between mb-2">
                <h5 className="font-medium">{trend.trend}</h5>
                <Badge variant={trend.impact === 'High' ? 'default' : 'secondary'}>
                  {trend.impact} Impact
                </Badge>
              </div>
              <p className="text-sm text-neutral-600">{trend.duration}</p>
              {trend.description && (
                <p className="text-sm mt-2">{trend.description}</p>
              )}
            </CardContent>
          </Card>
        ))}
      </div>
    </div>

    {analysis.emerging_trends.length > 0 && (
      <div>
        <h4 className="font-semibold mb-3">Emerging Trends</h4>
        <div className="flex flex-wrap gap-2">
          {analysis.emerging_trends.map((trend, index) => (
            <Badge key={index} variant="outline" className="bg-purple-50 text-purple-700">
              <Zap className="h-3 w-3 mr-1" />
              {trend.trend}
            </Badge>
          ))}
        </div>
      </div>
    )}

    {analysis.seasonal_factors.length > 0 && (
      <div>
        <h4 className="font-semibold mb-3">Seasonal Factors</h4>
        <div className="flex flex-wrap gap-2">
          {analysis.seasonal_factors.map((factor, index) => (
            <Badge key={index} variant="secondary">{factor}</Badge>
          ))}
        </div>
      </div>
    )}
  </div>
);

const PositioningAnalysisSection: React.FC<{ positioning: CompetitivePositioning }> = ({ positioning }) => (
  <div className="space-y-6">
    <div className="bg-gradient-to-r from-blue-50 to-green-50 p-4 rounded-lg">
      <h4 className="font-semibold mb-2">Unique Value Proposition</h4>
      <p className="text-lg font-medium text-blue-800">{positioning.unique_value_proposition}</p>
    </div>

    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
      <div>
        <h4 className="font-semibold mb-3 text-green-700">Strengths & Advantages</h4>
        <div className="space-y-2">
          {positioning.strengths.map((strength, index) => (
            <div key={index} className="flex items-center gap-2">
              <CheckCircle className="h-4 w-4 text-green-500" />
              <span className="text-sm">{strength}</span>
            </div>
          ))}
          {positioning.competitive_advantages.map((advantage, index) => (
            <div key={index} className="flex items-center gap-2">
              <Award className="h-4 w-4 text-blue-500" />
              <span className="text-sm">{advantage}</span>
            </div>
          ))}
        </div>
      </div>

      <div>
        <h4 className="font-semibold mb-3 text-orange-700">Areas for Improvement</h4>
        <div className="space-y-2">
          {positioning.weaknesses.map((weakness, index) => (
            <div key={index} className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-orange-500" />
              <span className="text-sm">{weakness}</span>
            </div>
          ))}
        </div>

        <h4 className="font-semibold mb-3 mt-4 text-purple-700">Opportunities</h4>
        <div className="space-y-2">
          {positioning.opportunities.map((opportunity, index) => (
            <div key={index} className="flex items-center gap-2">
              <Lightbulb className="h-4 w-4 text-purple-500" />
              <span className="text-sm">{opportunity}</span>
            </div>
          ))}
        </div>
      </div>
    </div>

    <div className="bg-neutral-50 p-4 rounded-lg">
      <h4 className="font-semibold mb-2">Market Position</h4>
      <div className="flex items-center gap-4">
        <Badge variant="outline" className="text-lg px-3 py-1">
          {positioning.market_position}
        </Badge>
        <span className="text-sm text-neutral-600">
          Recommended: {positioning.recommended_positioning}
        </span>
      </div>
    </div>
  </div>
);

export default MarketInsightsPanel;
