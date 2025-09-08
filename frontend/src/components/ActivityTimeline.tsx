import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
} from "@/components/ui/card";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Progress } from "@/components/ui/progress";
import {
  Loader2,
  Activity,
  Info,
  Search,
  TextSearch,
  Brain,
  Pen,
  ChevronDown,
  ChevronUp,
  Image,
  Target,
  TrendingUp,
  Lightbulb,
  CheckCircle,
  AlertTriangle,
  Users,
  BarChart3,
} from "lucide-react";
import { useEffect, useState } from "react";

export interface ProcessedEvent {
  title: string;
  data: any;
  type?: 'research' | 'ad_generation';
  phase?: string;
  progress?: number;
  status?: 'pending' | 'processing' | 'completed' | 'failed';
}

interface ActivityTimelineProps {
  processedEvents: ProcessedEvent[];
  isLoading: boolean;
  mode?: 'research' | 'ad_generation';
}

export function ActivityTimeline({
  processedEvents,
  isLoading,
  mode = 'research',
}: ActivityTimelineProps) {
  const [isTimelineCollapsed, setIsTimelineCollapsed] =
    useState<boolean>(false);

  const getEventIcon = (event: ProcessedEvent, index: number) => {
    const { title, type = mode, phase, status } = event;

    // Handle loading states
    if (index === 0 && isLoading && processedEvents.length === 0) {
      return <Loader2 className="h-4 w-4 text-neutral-400 animate-spin" />;
    }

    if (status === 'processing' || (isLoading && index === processedEvents.length - 1)) {
      return <Loader2 className="h-4 w-4 text-neutral-400 animate-spin" />;
    }

    if (status === 'completed') {
      return <CheckCircle className="h-4 w-4 text-green-400" />;
    }

    if (status === 'failed') {
      return <AlertTriangle className="h-4 w-4 text-red-400" />;
    }

    // Ad generation specific icons
    if (type === 'ad_generation' || mode === 'ad_generation') {
      if (phase === 'market_analysis' || title.toLowerCase().includes('market') || title.toLowerCase().includes('analysis')) {
        return <BarChart3 className="h-4 w-4 text-blue-400" />;
      }
      if (phase === 'competitive_intelligence' || title.toLowerCase().includes('competitor') || title.toLowerCase().includes('intelligence')) {
        return <Users className="h-4 w-4 text-purple-400" />;
      }
      if (phase === 'trend_research' || title.toLowerCase().includes('trend')) {
        return <TrendingUp className="h-4 w-4 text-green-400" />;
      }
      if (phase === 'concept_generation' || title.toLowerCase().includes('concept')) {
        return <Lightbulb className="h-4 w-4 text-yellow-400" />;
      }
      if (phase === 'ad_generation' || title.toLowerCase().includes('generating') || title.toLowerCase().includes('image')) {
        return <Image className="h-4 w-4 text-pink-400" />;
      }
      if (phase === 'quality_validation' || title.toLowerCase().includes('quality') || title.toLowerCase().includes('validation')) {
        return <Target className="h-4 w-4 text-orange-400" />;
      }
    }

    // Research mode icons (original functionality)
    if (title.toLowerCase().includes("generating")) {
      return <TextSearch className="h-4 w-4 text-neutral-400" />;
    } else if (title.toLowerCase().includes("thinking")) {
      return <Loader2 className="h-4 w-4 text-neutral-400 animate-spin" />;
    } else if (title.toLowerCase().includes("reflection")) {
      return <Brain className="h-4 w-4 text-neutral-400" />;
    } else if (title.toLowerCase().includes("research")) {
      return <Search className="h-4 w-4 text-neutral-400" />;
    } else if (title.toLowerCase().includes("finalizing")) {
      return <Pen className="h-4 w-4 text-neutral-400" />;
    }

    return <Activity className="h-4 w-4 text-neutral-400" />;
  };

  const getStatusColor = (status?: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-500';
      case 'failed':
        return 'bg-red-500';
      case 'processing':
        return 'bg-blue-500';
      default:
        return 'bg-neutral-600';
    }
  };

  const getPhaseLabel = (phase?: string) => {
    const phaseLabels: Record<string, string> = {
      'market_analysis': 'Market Analysis',
      'competitive_intelligence': 'Competitive Intelligence',
      'trend_research': 'Trend Research',
      'concept_generation': 'Concept Generation',
      'ad_generation': 'Ad Generation',
      'quality_validation': 'Quality Validation'
    };
    return phaseLabels[phase || ''] || phase || '';
  };

  useEffect(() => {
    if (!isLoading && processedEvents.length !== 0) {
      setIsTimelineCollapsed(true);
    }
  }, [isLoading, processedEvents]);

  const timelineTitle = mode === 'ad_generation' ? 'Ad Generation Progress' : 'Research';

  return (
    <Card className="border-none rounded-lg bg-neutral-700 max-h-96">
      <CardHeader>
        <CardDescription className="flex items-center justify-between">
          <div
            className="flex items-center justify-start text-sm w-full cursor-pointer gap-2 text-neutral-100"
            onClick={() => setIsTimelineCollapsed(!isTimelineCollapsed)}
          >
            {timelineTitle}
            {isTimelineCollapsed ? (
              <ChevronDown className="h-4 w-4 mr-2" />
            ) : (
              <ChevronUp className="h-4 w-4 mr-2" />
            )}
          </div>
          {mode === 'ad_generation' && processedEvents.length > 0 && (
            <div className="flex items-center gap-2 text-xs text-neutral-400">
              <span>{processedEvents.filter(e => e.status === 'completed').length}/{processedEvents.length} steps</span>
            </div>
          )}
        </CardDescription>
      </CardHeader>
      {!isTimelineCollapsed && (
        <ScrollArea className="max-h-96 overflow-y-auto">
          <CardContent>
            {isLoading && processedEvents.length === 0 && (
              <div className="relative pl-8 pb-4">
                <div className="absolute left-3 top-3.5 h-full w-0.5 bg-neutral-800" />
                <div className="absolute left-0.5 top-2 h-5 w-5 rounded-full bg-neutral-800 flex items-center justify-center ring-4 ring-neutral-900">
                  <Loader2 className="h-3 w-3 text-neutral-400 animate-spin" />
                </div>
                <div>
                  <p className="text-sm text-neutral-300 font-medium">
                    Searching...
                  </p>
                </div>
              </div>
            )}
            {processedEvents.length > 0 ? (
              <div className="space-y-0">
                {processedEvents.map((eventItem, index) => (
                  <div key={index} className="relative pl-8 pb-4">
                    {index < processedEvents.length - 1 ||
                    (isLoading && index === processedEvents.length - 1) ? (
                      <div className={`absolute left-3 top-3.5 h-full w-0.5 ${getStatusColor(eventItem.status)}`} />
                    ) : null}
                    <div className={`absolute left-0.5 top-2 h-6 w-6 rounded-full ${getStatusColor(eventItem.status)} flex items-center justify-center ring-4 ring-neutral-700`}>
                      {getEventIcon(eventItem, index)}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center justify-between mb-1">
                        <p className="text-sm text-neutral-200 font-medium">
                          {eventItem.phase ? getPhaseLabel(eventItem.phase) : eventItem.title}
                        </p>
                        {eventItem.progress !== undefined && (
                          <span className="text-xs text-neutral-400">
                            {eventItem.progress}%
                          </span>
                        )}
                      </div>

                      {/* Progress bar for ad generation phases */}
                      {mode === 'ad_generation' && eventItem.progress !== undefined && (
                        <div className="mb-2">
                          <Progress
                            value={eventItem.progress}
                            className="h-1 bg-neutral-600"
                          />
                        </div>
                      )}

                      {/* Event description */}
                      <p className="text-xs text-neutral-300 leading-relaxed mb-1">
                        {eventItem.title !== (eventItem.phase ? getPhaseLabel(eventItem.phase) : '') ? eventItem.title : ''}
                      </p>

                      {/* Event data */}
                      {eventItem.data && (
                        <p className="text-xs text-neutral-400 leading-relaxed">
                          {typeof eventItem.data === "string"
                            ? eventItem.data
                            : Array.isArray(eventItem.data)
                            ? (eventItem.data as string[]).join(", ")
                            : typeof eventItem.data === "object"
                            ? Object.keys(eventItem.data).length > 0
                              ? `${Object.keys(eventItem.data).length} items processed`
                              : "Processing..."
                            : JSON.stringify(eventItem.data)}
                        </p>
                      )}

                      {/* Status indicator for ad generation */}
                      {mode === 'ad_generation' && eventItem.status && (
                        <div className="flex items-center gap-1 mt-1">
                          {eventItem.status === 'completed' && (
                            <CheckCircle className="h-3 w-3 text-green-400" />
                          )}
                          {eventItem.status === 'failed' && (
                            <AlertTriangle className="h-3 w-3 text-red-400" />
                          )}
                          {eventItem.status === 'processing' && (
                            <Loader2 className="h-3 w-3 text-blue-400 animate-spin" />
                          )}
                          <span className={`text-xs capitalize ${
                            eventItem.status === 'completed' ? 'text-green-400' :
                            eventItem.status === 'failed' ? 'text-red-400' :
                            eventItem.status === 'processing' ? 'text-blue-400' :
                            'text-neutral-400'
                          }`}>
                            {eventItem.status}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                {isLoading && processedEvents.length > 0 && (
                  <div className="relative pl-8 pb-4">
                    <div className="absolute left-0.5 top-2 h-5 w-5 rounded-full bg-blue-500 flex items-center justify-center ring-4 ring-neutral-700">
                      <Loader2 className="h-3 w-3 text-neutral-400 animate-spin" />
                    </div>
                    <div>
                      <p className="text-sm text-neutral-300 font-medium">
                        {mode === 'ad_generation' ? 'Processing...' : 'Searching...'}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            ) : !isLoading ? ( // Only show "No activity" if not loading and no events
              <div className="flex flex-col items-center justify-center h-full text-neutral-500 pt-10">
                <Info className="h-6 w-6 mb-3" />
                <p className="text-sm">
                  {mode === 'ad_generation' ? 'No ad generation activity' : 'No activity to display'}.
                </p>
                <p className="text-xs text-neutral-600 mt-1">
                  {mode === 'ad_generation'
                    ? 'Timeline will update during ad generation'
                    : 'Timeline will update during processing'
                  }.
                </p>
              </div>
            ) : null}
          </CardContent>
        </ScrollArea>
      )}
    </Card>
  );
}
