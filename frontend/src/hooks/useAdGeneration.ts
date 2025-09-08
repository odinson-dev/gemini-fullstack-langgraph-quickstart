import { useState, useCallback, useRef, useEffect } from 'react';

// Types matching backend models
interface AdGenerationRequest {
  productImages: File[];
  logoUrl?: string;
  websiteUrl?: string;
  adCount: number;
  brandGuidelines?: string;
  targetAudience?: string;
  marketFocus: string;
}

interface GeneratedAd {
  id: string;
  concept_id: string;
  image_url: string;
  raw_base64: string;
  concept: {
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
  };
  market_insights?: any;
  quality_score: number;
  generation_timestamp: string;
  aspect_ratio: string;
  status: 'generating' | 'completed' | 'failed';
}

interface MarketInsights {
  product_analysis?: any;
  brand_analysis?: any;
  competitor_analysis?: any[];
  trend_analysis?: any;
  competitive_positioning?: any;
}

interface GenerationStatus {
  job_id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  progress: number;
  current_step?: string;
  generated_ads: GeneratedAd[];
  market_insights?: MarketInsights;
  error_message?: string;
}

interface AdGenerationResponse {
  job_id: string;
  status: string;
  generated_ads: GeneratedAd[];
  market_insights?: MarketInsights;
  concepts: any[];
  created_at: string;
  estimated_completion?: string;
}

interface UseAdGenerationReturn {
  generateAds: (request: AdGenerationRequest) => Promise<void>;
  cancelGeneration: () => void;
  status: GenerationStatus | null;
  ads: GeneratedAd[];
  marketInsights: MarketInsights | null;
  isLoading: boolean;
  error: string | null;
  progress: number;
  currentStep: string;
  connectionType: 'websocket' | 'polling' | 'sse' | null;
  reset: () => void;
}

export const useAdGeneration = (apiUrl: string = '/api'): UseAdGenerationReturn => {
  const [status, setStatus] = useState<GenerationStatus | null>(null);
  const [ads, setAds] = useState<GeneratedAd[]>([]);
  const [marketInsights, setMarketInsights] = useState<MarketInsights | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);
  const [currentStep, setCurrentStep] = useState('');
  const [connectionType, setConnectionType] = useState<'websocket' | 'polling' | 'sse' | null>(null);

  const abortControllerRef = useRef<AbortController | null>(null);
  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Cleanup function
  const cleanup = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
    }
  }, []);

  // Reset hook state
  const reset = useCallback(() => {
    cleanup();
    setStatus(null);
    setAds([]);
    setMarketInsights(null);
    setIsLoading(false);
    setError(null);
    setProgress(0);
    setCurrentStep('');
    setConnectionType(null);
  }, [cleanup]);


  // Start polling for status updates (fallback)
  const startPolling = useCallback((jobId: string) => {
    cleanup(); // Clean up any existing connections

    const pollStatus = async () => {
      try {
        const response = await fetch(`${apiUrl}/ad-generation/${jobId}/status`, {
          signal: abortControllerRef.current?.signal,
        });

        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const statusData: GenerationStatus = await response.json();
        setStatus(statusData);
        setAds(statusData.generated_ads || []);
        setMarketInsights(statusData.market_insights || null);
        setProgress(statusData.progress || 0);
        setCurrentStep(statusData.current_step || '');

        // Update step messages based on progress
        if (statusData.progress < 20) {
          setCurrentStep('Analyzing product images...');
        } else if (statusData.progress < 40) {
          setCurrentStep('Researching market and competitors...');
        } else if (statusData.progress < 60) {
          setCurrentStep('Generating ad concepts...');
        } else if (statusData.progress < 80) {
          setCurrentStep('Creating ad images...');
        } else if (statusData.progress < 100) {
          setCurrentStep('Finalizing quality validation...');
        }

        // Stop polling when complete or failed
        if (statusData.status === 'completed' || statusData.status === 'failed') {
          cleanup();
          setIsLoading(false);

          if (statusData.status === 'failed') {
            setError(statusData.error_message || 'Ad generation failed');
          }
        }
      } catch (err: any) {
        if (err.name === 'AbortError') {
          // Request was cancelled, ignore
          return;
        }

        console.error('Status polling error:', err);
        setError(`Failed to check generation status: ${err.message}`);
        cleanup();
        setIsLoading(false);
      }
    };

    // Set connection type
    setConnectionType('polling');

    // Initial poll
    pollStatus();

    // Set up polling interval (every 3 seconds as fallback)
    pollingIntervalRef.current = setInterval(pollStatus, 3000);
  }, [apiUrl, cleanup]);

  // Start real-time updates using Server-Sent Events with retry mechanism
  const startRealTimeUpdates = useCallback((jobId: string) => {
    console.log('Starting real-time updates with retry mechanism');
    startSSEWithRetry(jobId);
  }, []);

  // SSE connection function with retry mechanism
  const startSSEWithRetry = useCallback((jobId: string, retryCount: number = 0) => {
    const maxRetries = 3;
    const retryDelay = Math.min(1000 * Math.pow(2, retryCount), 10000); // Exponential backoff, max 10s

    console.log(`Attempting SSE connection for job ${jobId} (attempt ${retryCount + 1})`);

    const eventSource = new EventSource(`${apiUrl}/ad-generation/${jobId}/stream`);

    let connectionConfirmed = false;

    eventSource.onopen = () => {
      console.log('SSE connection opened successfully');
    };

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        // Confirm connection on first message
        if (!connectionConfirmed) {
          connectionConfirmed = true;
          setConnectionType('sse');
          console.log('SSE connection confirmed');
        }

        if (data.event === 'connected') {
          console.log('SSE connection confirmed by server');
        } else if (data.event === 'status_update') {
          const statusData = data.data;
          console.log('Received status update:', statusData.current_step);

          setStatus(statusData);
          setAds(statusData.generated_ads || []);
          setMarketInsights(statusData.market_insights || null);
          setProgress(statusData.progress || 0);
          setCurrentStep(statusData.current_step || '');

          // Stop when complete or failed
          if (statusData.status === 'completed' || statusData.status === 'failed') {
            eventSource.close();
            setIsLoading(false);

            if (statusData.status === 'failed') {
              setError(statusData.error_message || 'Ad generation failed');
            }
          }
        } else if (data.event === 'keepalive') {
          // Keepalive message - just log it
          console.log('SSE keepalive received');
        } else if (data.event === 'error') {
          console.error('SSE server error:', data.data);
          setError(`Server error: ${data.data.error}`);
        }
      } catch (err) {
        console.error('Failed to parse SSE message:', err, 'Raw data:', event.data);
      }
    };

    eventSource.onerror = (error) => {
      console.error(`SSE connection error (attempt ${retryCount + 1}):`, error);

      if (!connectionConfirmed && retryCount < maxRetries) {
        console.log(`Retrying SSE connection in ${retryDelay}ms...`);
        eventSource.close();

        setTimeout(() => {
          startSSEWithRetry(jobId, retryCount + 1);
        }, retryDelay);
      } else {
        console.log('SSE failed permanently, falling back to polling');
        eventSource.close();
        setConnectionType('polling');
        startPolling(jobId);
      }
    };

    // Store reference for cleanup
    const cleanupSSE = () => {
      eventSource.close();
    };

    // Add to cleanup function
    return cleanupSSE;
  }, [apiUrl]);

  // Main ad generation function
  const generateAds = useCallback(async (request: AdGenerationRequest) => {
    try {
      reset();
      setIsLoading(true);
      setError(null);
      setProgress(0);
      setCurrentStep('Preparing request...');

      // Create FormData for file uploads
      const formData = new FormData();

      // Add product images
      request.productImages.forEach((file) => {
        formData.append('product_images', file);
      });

      // Add other fields
      if (request.logoUrl) formData.append('logo_url', request.logoUrl);
      if (request.websiteUrl) formData.append('website_url', request.websiteUrl);
      formData.append('ad_count', request.adCount.toString());
      if (request.brandGuidelines) formData.append('brand_guidelines', request.brandGuidelines);
      if (request.targetAudience) formData.append('target_audience', request.targetAudience);
      formData.append('market_focus', request.marketFocus);

      // Create abort controller for cancellation
      abortControllerRef.current = new AbortController();

      setCurrentStep('Uploading images and starting analysis...');

      // Make the API request to the full deep search endpoint
      const response = await fetch(`${apiUrl}/generate-ads`, {
        method: 'POST',
        body: formData,
        signal: abortControllerRef.current.signal,
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ message: 'Unknown error' }));
        throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
      }

      const responseData: AdGenerationResponse = await response.json();

      // Add a small delay to ensure background processing has started
      await new Promise(resolve => setTimeout(resolve, 500));

      // Start real-time updates for both modes
      startRealTimeUpdates(responseData.job_id);

    } catch (err: any) {
      if (err.name === 'AbortError') {
        setError('Ad generation was cancelled');
      } else {
        console.error('Ad generation error:', err);
        setError(`Failed to start ad generation: ${err.message}`);
      }
      setIsLoading(false);
      cleanup();
    }
  }, [apiUrl, reset, startPolling, cleanup]);

  // Cancel generation
  const cancelGeneration = useCallback(() => {
    cleanup();
    setIsLoading(false);
    setError('Ad generation was cancelled');
  }, [cleanup]);

  // Cleanup on unmount
  useEffect(() => {
    return cleanup;
  }, [cleanup]);

  return {
    generateAds,
    cancelGeneration,
    status,
    ads,
    marketInsights,
    isLoading,
    error,
    progress,
    currentStep,
    connectionType,
    reset,
  };
};

// Additional hooks for specific functionality
export const useAdExport = (apiUrl: string = '/api') => {
  const [isExporting, setIsExporting] = useState(false);
  const [exportError, setExportError] = useState<string | null>(null);

  const exportAds = useCallback(async (
    adIds: string[],
    format: string = 'instagram_post'
  ): Promise<string | null> => {
    try {
      setIsExporting(true);
      setExportError(null);

      const response = await fetch(`${apiUrl}/ads/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ad_ids: adIds,
          format,
          include_metadata: true,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ message: 'Export failed' }));
        throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
      }

      const exportData = await response.json();
      return exportData.export_url;

    } catch (err: any) {
      console.error('Export error:', err);
      setExportError(`Export failed: ${err.message}`);
      return null;
    } finally {
      setIsExporting(false);
    }
  }, [apiUrl]);

  return {
    exportAds,
    isExporting,
    exportError,
  };
};

// Hook for batch export with progress tracking
export const useBatchExport = (apiUrl: string = '/api') => {
  const [isExporting, setIsExporting] = useState(false);
  const [exportJobId, setExportJobId] = useState<string | null>(null);
  const [exportStatus, setExportStatus] = useState<any>(null);
  const [exportUrl, setExportUrl] = useState<string | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);

  const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  const cleanup = useCallback(() => {
    if (pollingIntervalRef.current) {
      clearInterval(pollingIntervalRef.current);
      pollingIntervalRef.current = null;
    }
  }, []);

  const startBatchExport = useCallback(async (
    adIds: string[],
    format: string = 'instagram_post',
    includeMetadata: boolean = true
  ): Promise<string | null> => {
    try {
      setIsExporting(true);
      setExportError(null);
      setExportJobId(null);
      setExportStatus(null);
      setExportUrl(null);

      const response = await fetch(`${apiUrl}/ads/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ad_ids: adIds,
          format,
          include_metadata: includeMetadata,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ message: 'Batch export failed' }));
        throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
      }

      const exportData = await response.json();
      const jobId = exportData.export_job_id;

      setExportJobId(jobId);

      // Start polling for status updates
      const pollStatus = async () => {
        try {
          const statusResponse = await fetch(`${apiUrl}/export/${jobId}/status`);

          if (!statusResponse.ok) {
            throw new Error(`Status check failed: ${statusResponse.statusText}`);
          }

          const statusData = await statusResponse.json();
          setExportStatus(statusData);

          // Stop polling when complete or failed
          if (statusData.status === 'completed') {
            setExportUrl(statusData.export_url);
            cleanup();
            setIsExporting(false);
          } else if (statusData.status === 'failed') {
            setExportError('Batch export failed');
            cleanup();
            setIsExporting(false);
          }
        } catch (err: any) {
          console.error('Export status polling error:', err);
          setExportError(`Failed to check export status: ${err.message}`);
          cleanup();
          setIsExporting(false);
        }
      };

      // Initial poll
      pollStatus();

      // Set up polling interval (every 2 seconds)
      pollingIntervalRef.current = setInterval(pollStatus, 2000);

      return jobId;

    } catch (err: any) {
      console.error('Batch export error:', err);
      setExportError(`Batch export failed: ${err.message}`);
      setIsExporting(false);
      return null;
    }
  }, [apiUrl, cleanup]);

  const cancelBatchExport = useCallback(() => {
    cleanup();
    setIsExporting(false);
    setExportError('Batch export was cancelled');
  }, [cleanup]);

  // Cleanup on unmount
  useEffect(() => {
    return cleanup;
  }, [cleanup]);

  return {
    startBatchExport,
    cancelBatchExport,
    isExporting,
    exportJobId,
    exportStatus,
    exportUrl,
    exportError,
  };
};

// Hook for single ad export
export const useSingleAdExport = (apiUrl: string = '/api') => {
  const [isExporting, setIsExporting] = useState<Record<string, boolean>>({});
  const [exportUrls, setExportUrls] = useState<Record<string, string>>({});

  const exportSingleAd = useCallback(async (
    adId: string,
    format: string = 'instagram_post'
  ): Promise<string | null> => {
    try {
      setIsExporting(prev => ({ ...prev, [adId]: true }));

      const response = await fetch(`${apiUrl}/ads/${adId}/export`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          format,
          include_metadata: true,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({ message: 'Export failed' }));
        throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
      }

      const exportData = await response.json();
      const exportUrl = exportData.export_url;

      setExportUrls(prev => ({ ...prev, [adId]: exportUrl }));
      return exportUrl;

    } catch (err: any) {
      console.error('Single ad export error:', err);
      return null;
    } finally {
      setIsExporting(prev => ({ ...prev, [adId]: false }));
    }
  }, [apiUrl]);

  return {
    exportSingleAd,
    isExporting,
    exportUrls,
  };
};
