import { useState } from 'react';
import { api } from '../services/api';
import { MessageSquare, Calendar, Target, Fingerprint, Clock, AlertCircle } from 'lucide-react';
import { StatusBadge } from './Dashboard';

const TextModeration = () => {
    const [text, setText] = useState('');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState<any>(null);
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!text.trim()) return;

        setLoading(true);
        setError(null);
        try {
            const res = await api.moderateText(text);
            setResult(res.data);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Moderation failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-5xl mx-auto space-y-8">
            <div>
                <h2 className="text-2xl font-bold text-slate-900">Text Moderation</h2>
                <p className="text-slate-500 font-medium tracking-tight">Detect toxic content, hate speech, and rule violations in text</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Input Card */}
                <div className="card p-8 space-y-6">
                    <form onSubmit={handleSubmit} className="space-y-6">
                        <div className="space-y-2">
                            <label className="text-xs font-bold text-slate-400 uppercase tracking-widest">Input Text Content</label>
                            <textarea
                                value={text}
                                onChange={(e) => setText(e.target.value)}
                                placeholder="Type or paste content to moderate..."
                                className="input min-h-[240px] resize-none text-slate-700 leading-relaxed p-4"
                            />
                        </div>
                        <button
                            type="submit"
                            disabled={loading || !text.trim()}
                            className="btn-primary w-full flex items-center justify-center gap-2"
                        >
                            {loading ? (
                                <>
                                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                                    Analyzing Content...
                                </>
                            ) : (
                                <>
                                    <MessageSquare size={18} />
                                    Run Moderation Pipeline
                                </>
                            )}
                        </button>
                    </form>

                    {error && (
                        <div className="p-4 bg-rose-50 border border-rose-100 rounded-lg flex items-center gap-3 text-rose-700 text-sm font-medium">
                            <AlertCircle size={18} />
                            {error}
                        </div>
                    )}
                </div>

                {/* Result Card */}
                <div className="space-y-6">
                    <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Execution Result</h3>
                    {result ? (
                        <div className="card overflow-visible relative">
                            <div className="absolute -top-3 right-6">
                                <StatusBadge status={result.final_status} />
                            </div>

                            <div className="p-8 space-y-8">
                                {/* Result Header */}
                                <div className="flex items-center justify-between">
                                    <div>
                                        <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Overall Confidence</p>
                                        <p className="text-3xl font-black text-slate-900">{(result.confidence * 100).toFixed(0)}%</p>
                                    </div>
                                    <div className="text-right">
                                        <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Decision Source</p>
                                        <div className="flex items-center gap-2 mt-1 justify-end">
                                            <span className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-xs font-bold uppercase">{result.decision_source}</span>
                                            <span className={`px-2 py-0.5 rounded text-xs font-bold uppercase ${result.used_ai ? 'bg-indigo-100 text-indigo-700' : 'bg-slate-100 text-slate-500'}`}>
                                                AI {result.used_ai ? 'Used' : 'Skipped'}
                                            </span>
                                        </div>
                                    </div>
                                </div>

                                {/* Reasons */}
                                <div className="space-y-3">
                                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Moderator Feedback / Reasons</p>
                                    <div className="space-y-2">
                                        {result.reasons && result.reasons.map((reason: string, idx: number) => (
                                            <div key={idx} className="p-3 bg-slate-50 border border-slate-100 rounded-lg">
                                                <p className="text-sm font-medium text-slate-700 leading-relaxed italic">
                                                    - {reason}
                                                </p>
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                {/* Metadata Grid */}
                                <div className="grid grid-cols-2 gap-4 pt-4 border-t border-slate-100">
                                    <MetaItem icon={<Target size={14} />} label="Upload ID" value={`#${result.upload_id}`} />
                                    <MetaItem icon={<Clock size={14} />} label="Analyzed At" value={new Date(result.timestamp).toLocaleTimeString()} />
                                    <MetaItem icon={<Fingerprint size={14} />} label="Rule Set" value={result.rule_flag ? "Violated" : "Passed"} />
                                    <MetaItem icon={<Calendar size={14} />} label="Used AI" value={result.used_ai ? "Yes" : "No"} />
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="card p-12 border-dashed flex flex-col items-center justify-center text-center space-y-4">
                            <div className="p-4 bg-slate-50 rounded-full">
                                <MessageSquare className="w-8 h-8 text-slate-300" />
                            </div>
                            <p className="text-sm font-medium text-slate-400 max-w-[200px]">
                                Submit text to see detailed moderation signals
                            </p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const MetaItem = ({ icon, label, value }: any) => (
    <div className="flex items-center gap-3">
        <div className="p-2 bg-slate-100 rounded-lg text-slate-400">
            {icon}
        </div>
        <div>
            <p className="text-[8px] font-bold text-slate-400 uppercase tracking-widest leading-none mb-1">{label}</p>
            <p className="text-xs font-bold text-slate-700">{value}</p>
        </div>
    </div>
);

export default TextModeration;
