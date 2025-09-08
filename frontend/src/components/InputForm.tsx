import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { SquarePen, Brain, Send, StopCircle, Zap, Cpu, Upload, Link, Image as ImageIcon, AlertTriangle, RefreshCw, X, CheckCircle, Lightbulb } from "lucide-react";
import { Textarea } from "@/components/ui/textarea";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

// Updated InputFormProps to support both research and ad generation
interface InputFormProps {
  onSubmit: (inputValue: string, effort: string, model: string) => void;
  onAdGenerationSubmit?: (adRequest: AdGenerationRequest) => void;
  onCancel: () => void;
  isLoading: boolean;
  hasHistory: boolean;
  mode?: 'research' | 'ads';
  error?: string | null;
  onRetry?: () => void;
  onClearError?: () => void;
}

// Ad generation request interface
interface AdGenerationRequest {
  productImages: File[];
  logoUrl?: string;
  websiteUrl?: string;
  adCount: number;
  brandGuidelines?: string;
  targetAudience?: string;
  marketFocus: string;
}

export const InputForm: React.FC<InputFormProps> = ({
  onSubmit,
  onAdGenerationSubmit,
  onCancel,
  isLoading,
  hasHistory,
  mode = 'research',
  error,
  onRetry,
  onClearError,
}) => {
  // Research mode state
  const [internalInputValue, setInternalInputValue] = useState("");
  const [effort, setEffort] = useState("medium");
  const [model, setModel] = useState("gemini-2.5-flash");

  // Ad generation mode state
  const [inputMode, setInputMode] = useState<'images' | 'website'>('images');
  const [productImages, setProductImages] = useState<File[]>([]);
  const [logoUrl, setLogoUrl] = useState("");
  const [websiteUrl, setWebsiteUrl] = useState("");
  const [adCount, setAdCount] = useState([3]);
  const [brandGuidelines, setBrandGuidelines] = useState("");
  const [targetAudience, setTargetAudience] = useState("");
  const [marketFocus, setMarketFocus] = useState("national");
  const [dragActive, setDragActive] = useState(false);

  const handleInternalSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!internalInputValue.trim()) return;
    onSubmit(internalInputValue, effort, model);
    setInternalInputValue("");
  };

  const handleAdGenerationSubmit = (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    if (!onAdGenerationSubmit) return;

    // Validate inputs based on mode
    if (inputMode === 'images' && productImages.length === 0) return;
    if (inputMode === 'website' && !websiteUrl.trim()) return;

    const adRequest: AdGenerationRequest = {
      productImages: inputMode === 'images' ? productImages : [],
      logoUrl: logoUrl || undefined,
      websiteUrl: inputMode === 'website' ? websiteUrl : undefined,
      adCount: adCount[0],
      brandGuidelines: brandGuidelines || undefined,
      targetAudience: targetAudience || undefined,
      marketFocus,
    };

    onAdGenerationSubmit(adRequest);

    // Reset form
    setInputMode('images');
    setProductImages([]);
    setLogoUrl("");
    setWebsiteUrl("");
    setAdCount([3]);
    setBrandGuidelines("");
    setTargetAudience("");
    setMarketFocus("national");
  };

  // File handling functions
  const handleFileSelect = (files: FileList | null) => {
    if (!files) return;
    const fileArray = Array.from(files);
    const imageFiles = fileArray.filter(file =>
      file.type.startsWith('image/') && file.size <= 10 * 1024 * 1024 // 10MB limit
    );
    setProductImages(prev => [...prev, ...imageFiles]);
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    handleFileSelect(e.dataTransfer.files);
  };

  const removeImage = (index: number) => {
    setProductImages(prev => prev.filter((_, i) => i !== index));
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    // Submit with Ctrl+Enter (Windows/Linux) or Cmd+Enter (Mac)
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      handleInternalSubmit();
    }
  };

  const isResearchSubmitDisabled = !internalInputValue.trim() || isLoading;
  const isAdSubmitDisabled = (inputMode === 'images' && productImages.length === 0) ||
                            (inputMode === 'website' && !websiteUrl.trim()) || isLoading;


  // Generate helpful error recovery suggestions
  const getErrorSuggestions = (errorMessage: string) => {
    const suggestions = [];

    if (errorMessage.toLowerCase().includes('network') || errorMessage.toLowerCase().includes('connection')) {
      suggestions.push({
        icon: <RefreshCw className="h-3 w-3" />,
        text: "Check your internet connection and try again"
      });
    }

    if (errorMessage.toLowerCase().includes('image') || errorMessage.toLowerCase().includes('file')) {
      suggestions.push({
        icon: <ImageIcon className="h-3 w-3" />,
        text: "Ensure images are under 10MB and in JPG/PNG/WebP format"
      });
    }

    if (errorMessage.toLowerCase().includes('api') || errorMessage.toLowerCase().includes('quota')) {
      suggestions.push({
        icon: <Zap className="h-3 w-3" />,
        text: "API limits reached - try again in a few minutes"
      });
    }

    if (errorMessage.toLowerCase().includes('timeout')) {
      suggestions.push({
        icon: <CheckCircle className="h-3 w-3" />,
        text: "Request timed out - try with fewer images or simpler content"
      });
    }

    if (errorMessage.toLowerCase().includes('validation') || errorMessage.toLowerCase().includes('invalid')) {
      suggestions.push({
        icon: <Lightbulb className="h-3 w-3" />,
        text: "Check your input data and try again with corrected information"
      });
    }

    // Default suggestions if no specific matches
    if (suggestions.length === 0) {
      suggestions.push({
        icon: <RefreshCw className="h-3 w-3" />,
        text: "Try refreshing the page or contact support if the issue persists"
      });
    }

    return suggestions;
  };

  if (mode === 'ads') {
    return (
      <div className="flex flex-col gap-4 p-4 bg-neutral-800 rounded-lg">
        {/* Enhanced Error Display */}
        {error && (
          <Alert className="border-red-500/50 bg-red-500/10">
            <AlertTriangle className="h-4 w-4 text-red-400" />
            <AlertDescription className="text-red-200">
              <div className="space-y-3">
                <div>
                  <p className="font-medium">Error</p>
                  <p className="text-sm mt-1">{error}</p>
                </div>

                {/* Helpful Suggestions */}
                <div className="border-t border-red-500/20 pt-3">
                  <p className="text-xs font-medium text-red-300 mb-2 flex items-center gap-1">
                    <Lightbulb className="h-3 w-3" />
                    Suggestions:
                  </p>
                  <div className="space-y-2">
                    {getErrorSuggestions(error).map((suggestion, index) => (
                      <div key={index} className="flex items-start gap-2 text-xs text-red-200">
                        <span className="text-red-400 mt-0.5">{suggestion.icon}</span>
                        <span>{suggestion.text}</span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Action Buttons */}
                {onRetry && (
                  <div className="flex gap-2 pt-2 border-t border-red-500/20">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={onRetry}
                      className="border-red-500/50 text-red-300 hover:bg-red-500/20"
                    >
                      <RefreshCw className="h-3 w-3 mr-1" />
                      Retry
                    </Button>
                    {onClearError && (
                      <Button
                        size="sm"
                        variant="ghost"
                        onClick={onClearError}
                        className="text-red-300 hover:bg-red-500/20"
                      >
                        <X className="h-3 w-3" />
                        Dismiss
                      </Button>
                    )}
                  </div>
                )}
              </div>
            </AlertDescription>
          </Alert>
        )}

        <Tabs defaultValue="upload" className="w-full">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="upload">Upload & Generate</TabsTrigger>
            <TabsTrigger value="settings">Settings</TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="space-y-4">
            {/* Input Mode Selector */}
            <div className="space-y-3">
              <Label className="text-white">Input Method</Label>
              <div className="flex gap-2">
                <Button
                  type="button"
                  variant={inputMode === 'images' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setInputMode('images')}
                  className="flex items-center gap-2"
                >
                  <Upload className="h-4 w-4" />
                  Upload Images
                </Button>
                <Button
                  type="button"
                  variant={inputMode === 'website' ? 'default' : 'outline'}
                  size="sm"
                  onClick={() => setInputMode('website')}
                  className="flex items-center gap-2"
                >
                  <Link className="h-4 w-4" />
                  Website URL
                </Button>
              </div>
            </div>

            {/* Generation Mode Info */}
            <div className="space-y-3">
              <div className="flex items-center gap-2 p-3 bg-blue-500/10 border border-blue-500/20 rounded-lg">
                <Brain className="h-5 w-5 text-blue-400" />
                <div>
                  <p className="text-sm font-medium text-blue-200">Deep Research Mode</p>
                  <p className="text-xs text-blue-300">AI-powered comprehensive analysis with market intelligence</p>
                </div>
              </div>
            </div>

            {/* Conditional Input Fields */}
            {inputMode === 'images' ? (
              <>
                {/* Product Images Upload */}
                <div className="space-y-2">
                  <Label className="text-white flex items-center gap-2">
                    <ImageIcon className="h-4 w-4" />
                    Product Images *
                  </Label>
              <div
                className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
                  dragActive
                    ? 'border-blue-400 bg-blue-400/10'
                    : 'border-neutral-600 hover:border-neutral-500'
                }`}
                onDragEnter={handleDrag}
                onDragLeave={handleDrag}
                onDragOver={handleDrag}
                onDrop={handleDrop}
              >
                <Upload className="h-8 w-8 mx-auto mb-2 text-neutral-400" />
                <p className="text-neutral-300 mb-2">
                  Drag & drop product images here, or click to select
                </p>
                <Input
                  type="file"
                  multiple
                  accept="image/*"
                  onChange={(e) => handleFileSelect(e.target.files)}
                  className="hidden"
                  id="image-upload"
                />
                <Label
                  htmlFor="image-upload"
                  className="inline-block px-4 py-2 bg-neutral-700 text-white rounded cursor-pointer hover:bg-neutral-600 transition-colors"
                >
                  Choose Files
                </Label>
                <p className="text-xs text-neutral-500 mt-2">
                  Supports JPG, PNG, WebP (max 10MB each)
                </p>
              </div>

              {/* Image Preview */}
              {productImages.length > 0 && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-4">
                  {productImages.map((file, index) => (
                    <div key={index} className="relative group">
                      <img
                        src={URL.createObjectURL(file)}
                        alt={`Product ${index + 1}`}
                        className="w-full h-20 object-cover rounded border border-neutral-600"
                      />
                      <button
                        type="button"
                        onClick={() => removeImage(index)}
                        className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-5 h-5 text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              )}
                </div>
              </>
            ) : (
              <>
                {/* Website URL Input */}
                <div className="space-y-2">
                  <Label className="text-white flex items-center gap-2">
                    <Link className="h-4 w-4" />
                    Website URL *
                  </Label>
                  <Input
                    type="url"
                    placeholder="https://example.com/products"
                    value={websiteUrl}
                    onChange={(e) => setWebsiteUrl(e.target.value)}
                    className="bg-neutral-700 border-neutral-600 text-white"
                  />
                  <p className="text-xs text-neutral-500">
                    The system will automatically extract product images from this website
                  </p>
                </div>
              </>
            )}

            {/* Brand Assets */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <Label className="text-white flex items-center gap-2">
                  <Link className="h-4 w-4" />
                  Logo URL (Optional)
                </Label>
                <Input
                  type="url"
                  placeholder="https://example.com/logo.png"
                  value={logoUrl}
                  onChange={(e) => setLogoUrl(e.target.value)}
                  className="bg-neutral-700 border-neutral-600 text-white"
                />
              </div>

              <div className="space-y-2">
                <Label className="text-white flex items-center gap-2">
                  <Link className="h-4 w-4" />
                  Website URL (Optional)
                </Label>
                <Input
                  type="url"
                  placeholder="https://example.com"
                  value={websiteUrl}
                  onChange={(e) => setWebsiteUrl(e.target.value)}
                  className="bg-neutral-700 border-neutral-600 text-white"
                />
              </div>
            </div>
          </TabsContent>

          <TabsContent value="settings" className="space-y-4">
            {/* Ad Count Slider */}
            <div className="space-y-2">
              <Label className="text-white">
                Number of Ads: {adCount[0]}
              </Label>
              <Slider
                value={adCount}
                onValueChange={setAdCount}
                max={10}
                min={1}
                step={1}
                className="w-full"
              />
            </div>

            {/* Market Focus */}
            <div className="space-y-2">
              <Label className="text-white">Market Focus</Label>
              <Select value={marketFocus} onValueChange={setMarketFocus}>
                <SelectTrigger className="bg-neutral-700 border-neutral-600 text-white">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent className="bg-neutral-700 border-neutral-600 text-white">
                  <SelectItem value="local">Local</SelectItem>
                  <SelectItem value="national">National</SelectItem>
                  <SelectItem value="global">Global</SelectItem>
                </SelectContent>
              </Select>
            </div>

            {/* Target Audience */}
            <div className="space-y-2">
              <Label className="text-white">Target Audience (Optional)</Label>
              <Input
                placeholder="e.g., Young professionals, Families, Students"
                value={targetAudience}
                onChange={(e) => setTargetAudience(e.target.value)}
                className="bg-neutral-700 border-neutral-600 text-white"
              />
            </div>

            {/* Brand Guidelines */}
            <div className="space-y-2">
              <Label className="text-white">Brand Guidelines (Optional)</Label>
              <Textarea
                placeholder="Describe your brand colors, tone, values, or any specific requirements..."
                value={brandGuidelines}
                onChange={(e) => setBrandGuidelines(e.target.value)}
                className="bg-neutral-700 border-neutral-600 text-white min-h-[100px]"
              />
            </div>
          </TabsContent>
        </Tabs>

        {/* Submit Button */}
        <div className="flex justify-end pt-4 border-t border-neutral-700">
          {isLoading ? (
            <Button
              type="button"
              variant="destructive"
              onClick={onCancel}
              className="flex items-center gap-2"
            >
              <StopCircle className="h-4 w-4" />
              Cancel Generation
            </Button>
          ) : (
            <Button
              type="button"
              onClick={handleAdGenerationSubmit}
              disabled={isAdSubmitDisabled}
              className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700"
            >
              <ImageIcon className="h-4 w-4" />
              Generate Ads
            </Button>
          )}
        </div>
      </div>
    );
  }

  // Original research form
  return (
    <div className="flex flex-col gap-2">
      {/* Enhanced Error Display for Research Mode */}
      {error && (
        <Alert className="border-red-500/50 bg-red-500/10 mx-3">
          <AlertTriangle className="h-4 w-4 text-red-400" />
          <AlertDescription className="text-red-200">
            <div className="space-y-3">
              <div>
                <p className="font-medium">Error</p>
                <p className="text-sm mt-1">{error}</p>
              </div>

              {/* Helpful Suggestions */}
              <div className="border-t border-red-500/20 pt-3">
                <p className="text-xs font-medium text-red-300 mb-2 flex items-center gap-1">
                  <Lightbulb className="h-3 w-3" />
                  Suggestions:
                </p>
                <div className="space-y-2">
                  {getErrorSuggestions(error).map((suggestion, index) => (
                    <div key={index} className="flex items-start gap-2 text-xs text-red-200">
                      <span className="text-red-400 mt-0.5">{suggestion.icon}</span>
                      <span>{suggestion.text}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Action Buttons */}
              {onRetry && (
                <div className="flex gap-2 pt-2 border-t border-red-500/20">
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={onRetry}
                    className="border-red-500/50 text-red-300 hover:bg-red-500/20"
                  >
                    <RefreshCw className="h-3 w-3 mr-1" />
                    Retry
                  </Button>
                  {onClearError && (
                    <Button
                      size="sm"
                      variant="ghost"
                      onClick={onClearError}
                      className="text-red-300 hover:bg-red-500/20"
                    >
                      <X className="h-3 w-3" />
                      Dismiss
                    </Button>
                  )}
                </div>
              )}
            </div>
          </AlertDescription>
        </Alert>
      )}

      <form
        onSubmit={handleInternalSubmit}
        className={`flex flex-col gap-2 p-3 pb-4`}
      >
      <div
        className={`flex flex-row items-center justify-between text-white rounded-3xl rounded-bl-sm ${
          hasHistory ? "rounded-br-sm" : ""
        } break-words min-h-7 bg-neutral-700 px-4 pt-3 `}
      >
        <Textarea
          value={internalInputValue}
          onChange={(e) => setInternalInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Who won the Euro 2024 and scored the most goals?"
          className={`w-full text-neutral-100 placeholder-neutral-500 resize-none border-0 focus:outline-none focus:ring-0 outline-none focus-visible:ring-0 shadow-none
                        md:text-base  min-h-[56px] max-h-[200px]`}
          rows={1}
        />
        <div className="-mt-3">
          {isLoading ? (
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="text-red-500 hover:text-red-400 hover:bg-red-500/10 p-2 cursor-pointer rounded-full transition-all duration-200"
              onClick={onCancel}
            >
              <StopCircle className="h-5 w-5" />
            </Button>
          ) : (
            <Button
              type="submit"
              variant="ghost"
              className={`${
                isResearchSubmitDisabled
                  ? "text-neutral-500"
                  : "text-blue-500 hover:text-blue-400 hover:bg-blue-500/10"
              } p-2 cursor-pointer rounded-full transition-all duration-200 text-base`}
              disabled={isResearchSubmitDisabled}
            >
              Search
              <Send className="h-5 w-5" />
            </Button>
          )}
        </div>
      </div>
      <div className="flex items-center justify-between">
        <div className="flex flex-row gap-2">
          <div className="flex flex-row gap-2 bg-neutral-700 border-neutral-600 text-neutral-300 focus:ring-neutral-500 rounded-xl rounded-t-sm pl-2  max-w-[100%] sm:max-w-[90%]">
            <div className="flex flex-row items-center text-sm">
              <Brain className="h-4 w-4 mr-2" />
              Effort
            </div>
            <Select value={effort} onValueChange={setEffort}>
              <SelectTrigger className="w-[120px] bg-transparent border-none cursor-pointer">
                <SelectValue placeholder="Effort" />
              </SelectTrigger>
              <SelectContent className="bg-neutral-700 border-neutral-600 text-neutral-300 cursor-pointer">
                <SelectItem
                  value="low"
                  className="hover:bg-neutral-600 focus:bg-neutral-600 cursor-pointer"
                >
                  Low
                </SelectItem>
                <SelectItem
                  value="medium"
                  className="hover:bg-neutral-600 focus:bg-neutral-600 cursor-pointer"
                >
                  Medium
                </SelectItem>
                <SelectItem
                  value="high"
                  className="hover:bg-neutral-600 focus:bg-neutral-600 cursor-pointer"
                >
                  High
                </SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-row gap-2 bg-neutral-700 border-neutral-600 text-neutral-300 focus:ring-neutral-500 rounded-xl rounded-t-sm pl-2  max-w-[100%] sm:max-w-[90%]">
            <div className="flex flex-row items-center text-sm ml-2">
              <Cpu className="h-4 w-4 mr-2" />
              Model
            </div>
            <Select value={model} onValueChange={setModel}>
              <SelectTrigger className="w-[150px] bg-transparent border-none cursor-pointer">
                <SelectValue placeholder="Model" />
              </SelectTrigger>
              <SelectContent className="bg-neutral-700 border-neutral-600 text-neutral-300 cursor-pointer">
                <SelectItem
                  value="gemini-2.5-flash"
                  className="hover:bg-neutral-600 focus:bg-neutral-600 cursor-pointer"
                >
                  <div className="flex items-center">
                    <Zap className="h-4 w-4 mr-2 text-orange-400" /> 2.5 Flash
                  </div>
                </SelectItem>
                <SelectItem
                  value="gemini-2.5-pro-preview-05-06"
                  className="hover:bg-neutral-600 focus:bg-neutral-600 cursor-pointer"
                >
                  <div className="flex items-center">
                    <Cpu className="h-4 w-4 mr-2 text-purple-400" /> 2.5 Pro
                  </div>
                </SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
        {hasHistory && (
          <Button
            className="bg-neutral-700 border-neutral-600 text-neutral-300 cursor-pointer rounded-xl rounded-t-sm pl-2 "
            variant="default"
            onClick={() => window.location.reload()}
          >
            <SquarePen size={16} />
            New Search
          </Button>
        )}
      </div>
    </form>
    </div>
  );
};
