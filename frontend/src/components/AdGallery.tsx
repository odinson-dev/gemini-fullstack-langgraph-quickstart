// @ts-nocheck
import React, { useState, useCallback } from 'react';
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Progress } from "@/components/ui/progress";
import { InputForm } from "@/components/InputForm";
import {
  Download,
  Eye,
  Star,
  Image as ImageIcon,
  CheckSquare,
  Square,
  Loader2,
  AlertCircle,
  CheckCircle,
  Sparkles
} from "lucide-react";

// Helper functions for status and quality
export const getStatusIcon = (status: string) => {
  try {
    switch (status) {
      case 'generating':
        return <Loader2 className="h-4 w-4 animate-spin text-blue-500" />;
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'failed':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      default:
        return <AlertCircle className="h-4 w-4 text-gray-400" />;
    }
  } catch (error) {
    console.error('Error in getStatusIcon:', error);
    return <AlertCircle className="h-4 w-4 text-gray-400" />;
  }
};

export const getQualityColor = (score: number) => {
  if (score >= 0.8) return 'bg-green-100 text-green-800';
  if (score >= 0.6) return 'bg-yellow-100 text-yellow-800';
  return 'bg-red-100 text-red-800';
};

// Types based on LLD specifications
interface AdConcept {
  concept_id: string;
  title: string;
  description: string;
  detailed_concept: string;
  visual_approach: string;
  key_elements: string[];
  cta_suggestion: string;
  target_emotion: string;
  quality_score: number;
  market_relevance_score: number;
  competitive_advantage: string;
  trend_alignment: string[];
}

interface MarketInsights {
  product_analysis?: any;
  brand_analysis?: any;
  competitor_analysis?: any[];
  trend_analysis?: any;
  competitive_positioning?: any;
}

interface GeneratedAd {
  id: string;
  concept_id: string;
  image_url: string;
  raw_base64: string;
  concept: AdConcept;
  market_insights?: MarketInsights;
  quality_score: number;
  generation_timestamp: string;
  aspect_ratio: string;
  status: 'generating' | 'completed' | 'failed';
}

interface AdGalleryProps {
  ads: GeneratedAd[];
  isLoading: boolean;
  error: string | null;
  progress: number;
  currentStep: string;
  onCancel: () => void;
  onAdGenerationSubmit?: (adRequest: any) => void;
  onSelect?: (adId: string) => void;
  onExport?: (selectedIds: string[], format: string) => void;
  onViewDetails?: (ad: GeneratedAd) => void;
}

export const AdGallery: React.FC<AdGalleryProps> = ({
  ads,
  isLoading,
  error,
  progress,
  currentStep,
  onCancel,
  onAdGenerationSubmit,
  onSelect,
  onExport,
  onViewDetails
}) => {
  const [selectedAds, setSelectedAds] = useState<Set<string>>(new Set());
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sortBy, setSortBy] = useState<'quality' | 'timestamp' | 'relevance'>('quality');

  // Sort ads based on selected criteria
  const sortedAds = React.useMemo(() => {
    return [...ads].sort((a, b) => {
      switch (sortBy) {
        case 'quality':
          return b.quality_score - a.quality_score;
        case 'timestamp':
          return new Date(b.generation_timestamp).getTime() - new Date(a.generation_timestamp).getTime();
        case 'relevance':
          return (b.concept?.market_relevance_score || 0) - (a.concept?.market_relevance_score || 0);
        default:
          return 0;
      }
    });
  }, [ads, sortBy]);

  const handleAdSelect = (adId: string, checked: boolean) => {
    const newSelected = new Set(selectedAds);
    if (checked) {
      newSelected.add(adId);
    } else {
      newSelected.delete(adId);
    }
    setSelectedAds(newSelected);
    onSelect?.(adId);
  };

  const handleSelectAll = () => {
    if (selectedAds.size === ads.length) {
      setSelectedAds(new Set());
    } else {
      setSelectedAds(new Set(ads.map(ad => ad.id)));
    }
  };

  const handleExport = (format: string) => {
    const selectedIds = Array.from(selectedAds);
    onExport?.(selectedIds, format);
  };


  // Show input form when no ads are available
  if (ads.length === 0 && !isLoading) {
    return (
      <div className="w-full">
        <InputForm
          mode="ads"
          onAdGenerationSubmit={onAdGenerationSubmit}
          onCancel={onCancel}
          isLoading={isLoading}
          hasHistory={false}
          error={error}
        />
      </div>
    );
  }

  // Show detailed progress/loading state when generating ads
  if (isLoading && ads.length === 0) {
    const getProgressIcon = () => {
      if (progress < 20) return "🔍"; // Analysis
      if (progress < 40) return "🌐"; // Web scraping
      if (progress < 60) return "🧠"; // Reflection
      if (progress < 80) return "🎨"; // Generation
      return "✅"; // Finalizing
    };

    const getProgressColor = () => {
      if (progress < 20) return "text-blue-500";
      if (progress < 40) return "text-green-500";
      if (progress < 60) return "text-purple-500";
      if (progress < 80) return "text-orange-500";
      return "text-emerald-500";
    };

    return (
      <Card className="w-full">
        <CardContent className="flex flex-col items-center justify-center py-12">
          <div className="flex flex-col items-center gap-6">
            <div className="relative">
              <div className={`text-6xl animate-bounce ${getProgressColor()}`}>
                {getProgressIcon()}
              </div>
              <div className="absolute inset-0 rounded-full border-2 border-current opacity-20 animate-ping"></div>
            </div>

            <div className="text-center space-y-3 max-w-md">
              <h3 className="text-xl font-bold text-neutral-700">Deep Research Ad Generation</h3>
              <div className="bg-neutral-50 rounded-lg p-4 border">
                <p className="text-neutral-700 font-medium text-sm">{currentStep}</p>
              </div>

              <div className="w-full max-w-xs">
                <Progress value={progress} className="h-3" />
                <div className="flex justify-between text-xs text-neutral-500 mt-2">
                  <span>{Math.round(progress)}% complete</span>
                  <span>Research Pipeline Active</span>
                </div>
              </div>

              {/* Research Pipeline Visualization */}
              <div className="grid grid-cols-5 gap-2 mt-4 w-full max-w-sm">
                {[
                  { step: "Analysis", active: progress >= 15, icon: "🔍" },
                  { step: "Web Search", active: progress >= 25, icon: "🌐" },
                  { step: "Reflection", active: progress >= 35, icon: "🧠" },
                  { step: "Market Research", active: progress >= 45, icon: "📊" },
                  { step: "Ad Creation", active: progress >= 70, icon: "🎨" }
                ].map((phase, index) => (
                  <div key={index} className="text-center">
                    <div className={`text-lg ${phase.active ? getProgressColor() : 'text-neutral-300'}`}>
                      {phase.icon}
                    </div>
                    <div className={`text-xs mt-1 ${phase.active ? 'text-neutral-600' : 'text-neutral-400'}`}>
                      {phase.step}
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <Button
              variant="outline"
              onClick={onCancel}
              className="flex items-center gap-2"
            >
              <Loader2 className="h-4 w-4 animate-spin" />
              Cancel Generation
            </Button>
          </div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="w-full space-y-4">
      {/* Header Controls */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <CardTitle className="flex items-center gap-2">
                <ImageIcon className="h-5 w-5" />
                Generated Ads ({ads.length})
              </CardTitle>

              {/* Select All */}
              <Button
                variant="outline"
                size="sm"
                onClick={handleSelectAll}
                className="flex items-center gap-2"
              >
                {selectedAds.size === ads.length ? (
                  <CheckSquare className="h-4 w-4" />
                ) : (
                  <Square className="h-4 w-4" />
                )}
                {selectedAds.size === ads.length ? 'Deselect All' : 'Select All'}
              </Button>
            </div>

            <div className="flex items-center gap-3">
              {/* Sort Options */}
              <Select value={sortBy} onValueChange={(value: any) => setSortBy(value)}>
                <SelectTrigger className="w-32">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="quality">Quality</SelectItem>
                  <SelectItem value="timestamp">Newest</SelectItem>
                  <SelectItem value="relevance">Relevance</SelectItem>
                </SelectContent>
              </Select>

              {/* View Mode */}
              <Select value={viewMode} onValueChange={(value: any) => setViewMode(value)}>
                <SelectTrigger className="w-24">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="grid">Grid</SelectItem>
                  <SelectItem value="list">List</SelectItem>
                </SelectContent>
              </Select>

              {/* Export Actions */}
              {selectedAds.size > 0 && (
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleExport('instagram_post')}
                    className="flex items-center gap-2"
                  >
                    <Download className="h-4 w-4" />
                    Export ({selectedAds.size})
                  </Button>
                  <Select onValueChange={handleExport}>
                    <SelectTrigger className="w-32">
                      <SelectValue placeholder="Format" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="instagram_post">Instagram Post</SelectItem>
                      <SelectItem value="instagram_story">Instagram Story</SelectItem>
                      <SelectItem value="png">PNG</SelectItem>
                      <SelectItem value="jpg">JPG</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              )}
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Ad Grid/List */}
      <div className={viewMode === 'grid'
        ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4"
        : "space-y-4"
      }>
        {sortedAds.map((ad) => (
          <AdCard
            key={ad.id}
            ad={ad}
            isSelected={selectedAds.has(ad.id)}
            onSelect={(checked) => handleAdSelect(ad.id, checked)}
            onViewDetails={() => onViewDetails?.(ad)}
            isLoading={isLoading}
            viewMode={viewMode}
          />
        ))}
      </div>

      {/* Selection Summary */}
      {selectedAds.size > 0 && (
        <Card className="bg-blue-50 border-blue-200">
          <CardContent className="py-3">
            <div className="flex items-center justify-between text-sm">
              <span className="text-blue-700">
                {selectedAds.size} ad{selectedAds.size !== 1 ? 's' : ''} selected
              </span>
              <div className="flex gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setSelectedAds(new Set())}
                >
                  Clear Selection
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

// Individual Ad Card Component
interface AdCardProps {
  ad: GeneratedAd;
  isSelected: boolean;
  onSelect: (checked: boolean) => void;
  onViewDetails: () => void;
  isLoading: boolean;
  viewMode: 'grid' | 'list';
}

const AdCard: React.FC<AdCardProps> = ({
  ad,
  isSelected,
  onSelect,
  onViewDetails,
  isLoading,
  viewMode
}) => {
  const [imageLoaded, setImageLoaded] = useState(false);

  return (
    <Card className={`relative overflow-hidden transition-all duration-200 ${
      isSelected ? 'ring-2 ring-blue-500 shadow-lg' : 'hover:shadow-md'
    } ${viewMode === 'list' ? 'flex' : ''}`}>
      {/* Selection Checkbox */}
      <div className="absolute top-2 left-2 z-10">
        <Checkbox
          checked={isSelected}
          onCheckedChange={onSelect}
          className="bg-white/80 backdrop-blur-sm"
        />
      </div>

      {/* Status Indicator */}
      <div className="absolute top-2 right-2 z-10">
        <div className="bg-white/80 backdrop-blur-sm rounded-full p-1">
          {(() => {
            try {
              return getStatusIcon(ad.status);
            } catch (error) {
              console.error('Error rendering status icon:', error);
              return <AlertCircle className="h-4 w-4 text-gray-400" />;
            }
          })()}
        </div>
      </div>

      <CardContent className={`p-0 ${viewMode === 'list' ? 'flex' : ''}`}>
        {/* Image Section */}
        <div className={`relative ${viewMode === 'list' ? 'w-48 flex-shrink-0' : 'aspect-square'}`}>
          {isLoading && (
            <div className="absolute inset-0 bg-neutral-100 flex items-center justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-neutral-400" />
            </div>
          )}

          <img
            src={ad.image_url || (ad.raw_base64?.startsWith('data:') ? ad.raw_base64 : `data:image/png;base64,${ad.raw_base64}`)}
            alt={ad.concept.title}
            className={`w-full h-full object-cover transition-opacity duration-300 ${
              imageLoaded ? 'opacity-100' : 'opacity-0'
            }`}
            onLoad={() => setImageLoaded(true)}
          />

          {/* Quality Score Badge */}
          <div className="absolute bottom-2 left-2">
            <Badge className={`text-xs ${getQualityColor(ad.quality_score)}`}>
              <Star className="h-3 w-3 mr-1" />
              {Math.round(ad.quality_score * 100)}%
            </Badge>
          </div>
        </div>

        {/* Content Section */}
        <div className={`p-4 ${viewMode === 'list' ? 'flex-1' : ''}`}>
          <div className="space-y-2">
            <h3 className="font-semibold text-sm line-clamp-2">
              {ad.concept.title}
            </h3>

            <p className="text-xs text-neutral-600 line-clamp-2">
              {ad.concept.description}
            </p>

            {/* Key Metrics */}
            <div className="flex items-center gap-2 text-xs text-neutral-500">
              <span>📊 {Math.round(ad.concept.market_relevance_score * 100)}% relevant</span>
              <span>•</span>
              <span>{ad.aspect_ratio}</span>
            </div>

            {/* Trend Alignment */}
            {ad.concept.trend_alignment && ad.concept.trend_alignment.length > 0 && (
              <div className="flex flex-wrap gap-1">
                {ad.concept.trend_alignment.slice(0, 2).map((trend, index) => (
                  <Badge key={index} variant="secondary" className="text-xs">
                    {trend}
                  </Badge>
                ))}
                {ad.concept.trend_alignment.length > 2 && (
                  <Badge variant="secondary" className="text-xs">
                    +{ad.concept.trend_alignment.length - 2}
                  </Badge>
                )}
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex gap-2 pt-2">
              <Button
                variant="outline"
                size="sm"
                onClick={onViewDetails}
                className="flex-1 text-xs"
              >
                <Eye className="h-3 w-3 mr-1" />
                Details
              </Button>
              <Button
                variant="outline"
                size="sm"
                onClick={() => {/* Export single ad */}}
                className="text-xs"
              >
                <Download className="h-3 w-3" />
              </Button>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
};

export default AdGallery;
