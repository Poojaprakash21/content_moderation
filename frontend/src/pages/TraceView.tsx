import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { api } from '../services/api';
import { ChevronLeft, Braces, Terminal, CheckCircle2, AlertTriangle, XCircle, Timer } from 'lucide-react';

const TraceView = () => {
    const { id } = useParams();
    const [trace, setTrace] = useState<any>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchTrace = async () => {
            try {
                const res = await api.getTrace(Number(id));
                setTrace(res.data);
            } catch (err) {
                console.error('Failed to fetch trace', err);
            } finally {
                setLoading(false);
            }
        };
        fetchTrace();
    }, [id]);

    if (loading) return (
        <div className="flex flex-col items-center justify-center p-20 animate-pulse text-slate-400 gap-4">
            <Braces size={48} strokeWidth={1} className="animate-spin" />
            <p className="font-bold uppercase tracking-widest text-xs">Decrypting Audit Log...</p>
        </div>
    );

    return (
        <div className="max-w-4xl mx-auto space-y-8">
            <div className="flex items-center justify-between">
                <Link to="/history" className="flex items-center gap-2 text-sm font-bold text-slate-500 hover:text-brand-600 transition-colors group">
                    <ChevronLeft size={16} className="group-hover:-translate-x-1 transition-transform" /> Back to History
                </Link>
                <div className="flex items-center gap-3">
                    <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest italic">IMMUTABLE AUDIT LOG</span>
                    <div className="w-2 h-2 bg-slate-200 rounded-full"></div>
                    <p className="text-sm font-bold text-slate-900 leading-none">UPLOAD #{id}</p>
                </div>
            </div>

            <div className="space-y-6">
                <h2 className="text-2xl font-black text-slate-900 flex items-center gap-3">
                    <Terminal className="text-brand-600" /> Pipeline Trace
                </h2>

                <div className="space-y-4">
                    {trace?.stages?.map((stage: any, index: number) => (
                        <StageNode key={index} stage={stage} isLast={index === trace.stages.length - 1} />
                    ))}
                </div>

                <div className="pt-8">
                    <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest mb-4">Raw JSON Object</h3>
                    <div className="card bg-slate-900 border-none p-6">
                        <pre className="text-xs text-blue-300 font-mono overflow-auto max-h-[500px] leading-relaxed">
                            {JSON.stringify(trace, null, 2)}
                        </pre>
                    </div>
                </div>
            </div>
        </div>
    );
};

const StageNode = ({ stage, isLast }: { stage: any, isLast: boolean }) => {
    const getIcon = () => {
        if (stage.status === 'skipped') return <XCircle className="text-slate-300" size={20} />;
        if (stage.decision === 'unsafe' || stage.final_status === 'rejected') return <XCircle className="text-rose-500" size={20} />;
        if (stage.decision === 'flagged' || stage.final_status === 'review') return <AlertTriangle className="text-amber-500" size={20} />;
        return <CheckCircle2 className="text-green-500" size={20} />;
    };

    return (
        <div className="relative group">
            {!isLast && <div className="absolute left-[24px] top-10 bottom-0 w-0.5 bg-slate-200 group-hover:bg-brand-200 transition-colors"></div>}

            <div className="flex gap-6 items-start">
                <div className="relative z-10 p-3 bg-white border-2 border-slate-100 rounded-full shadow-sm">
                    {getIcon()}
                </div>

                <div className="flex-1 pb-10">
                    <div className="card p-5 hover:border-brand-200 transition-all cursor-default group-hover:shadow-md">
                        <div className="flex items-center justify-between mb-4">
                            <h4 className="text-sm font-black text-slate-900 uppercase tracking-wider">{stage.stage.replace('_', ' ')}</h4>
                            <div className="flex items-center gap-3">
                                {stage.duration_ms !== undefined && (
                                    <div className="flex items-center gap-1.5 px-2 py-0.5 bg-slate-50 text-slate-500 rounded text-[10px] font-bold uppercase tracking-tight border border-slate-100">
                                        <Timer size={10} /> {stage.duration_ms}ms
                                    </div>
                                )}
                                {stage.decision && (
                                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-widest ${stage.decision === 'safe' || stage.decision === 'clean' ? 'bg-green-50 text-green-700 border border-green-100' : 'bg-rose-50 text-rose-700 border border-rose-100'
                                        }`}>
                                        {stage.decision}
                                    </span>
                                )}
                            </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            {Object.entries(stage).map(([key, value]) => {
                                if (['stage', 'duration_ms', 'decision', 'final_status'].includes(key)) return null;
                                if (Array.isArray(value) && value.length === 0) return null;

                                return (
                                    <div key={key} className="space-y-1">
                                        <p className="text-[9px] font-bold text-slate-400 uppercase tracking-widest leading-none">{key.replace('_', ' ')}</p>
                                        <div className="text-xs font-semibold text-slate-700">
                                            {key === 'reasons' && Array.isArray(value) ? (
                                                <ul className="list-disc list-inside">
                                                    {value.map((v, i) => <li key={i}>{v}</li>)}
                                                </ul>
                                            ) : typeof value === 'object' ? (
                                                JSON.stringify(value)
                                            ) : (
                                                String(value)
                                            )}
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default TraceView;
