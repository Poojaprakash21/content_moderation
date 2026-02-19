import { useState } from 'react';
import { api } from '../services/api';
import { Video, X, Film, Braces, Layers } from 'lucide-react';
import { StatusBadge } from './Dashboard';
import { Link } from 'react-router-dom';

const VideoModeration = () => {
    const [file, setFile] = useState<File | null>(null);
    const [preview, setPreview] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [result, setResult] = useState<any>(null);
    const [error, setError] = useState<string | null>(null);

    const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const selected = e.target.files?.[0];
        if (selected) {
            setFile(selected);
            setPreview(URL.createObjectURL(selected));
            setResult(null);
            setError(null);
        }
    };

    const handleUpload = async () => {
        if (!file) return;

        setLoading(true);
        setProgress(0);
        setError(null);
        try {
            const res = await api.moderateVideo(file, (p) => setProgress(p));
            setResult(res.data);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Video ingestion failed.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-5xl mx-auto space-y-8">
            <div>
                <h2 className="text-2xl font-bold text-slate-900">Video Moderation</h2>
                <p className="text-slate-500 font-medium tracking-tight">Frame-by-frame pipeline with aggregated safety scoring</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                <div className="space-y-6">
                    <div className="card p-8 space-y-6">
                        <div className="space-y-2">
                            <label className="text-xs font-bold text-slate-400 uppercase tracking-widest block">Video Content</label>
                            <div
                                className={`
                  border-2 border-dashed rounded-xl p-8 transition-all flex flex-col items-center justify-center min-h-[300px] gap-4 cursor-pointer
                  ${preview ? 'border-brand-500 bg-brand-50/20' : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50/50'}
                `}
                                onClick={() => !loading && document.getElementById('video-input')?.click()}
                            >
                                {preview ? (
                                    <video src={preview} className="max-h-[250px] rounded-lg shadow-sm" controls onClick={(e) => e.stopPropagation()} />
                                ) : (
                                    <>
                                        <div className="p-4 bg-slate-100 rounded-full text-slate-400">
                                            <Film size={32} />
                                        </div>
                                        <div>
                                            <p className="text-sm font-bold text-slate-900">Select video stream to moderate</p>
                                            <p className="text-xs text-slate-500 font-medium mt-1">MP4, AVI, WEBM (Max 50MB)</p>
                                        </div>
                                    </>
                                )}
                                <input id="video-input" type="file" className="hidden" accept="video/*" onChange={handleFileChange} />
                            </div>
                        </div>

                        {file && !loading && !result && (
                            <div className="flex items-center gap-3">
                                <button onClick={handleUpload} className="btn-primary flex-1">Start Pipeline Ingestion</button>
                                <button onClick={() => { setFile(null); setPreview(null) }} className="p-2 bg-slate-100 text-slate-600 rounded-lg hover:bg-rose-100 transition-colors">
                                    <X size={20} />
                                </button>
                            </div>
                        )}

                        {loading && (
                            <div className="space-y-4">
                                <div className="flex items-center justify-between text-xs font-bold text-slate-400 uppercase tracking-widest">
                                    <span>{progress < 100 ? 'Uploading stream...' : 'Extracting and moderating frames...'}</span>
                                    <span>{progress}%</span>
                                </div>
                                <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                                    <div className={`h-full bg-brand-600 transition-all duration-300 ${progress === 100 ? 'animate-pulse' : ''}`} style={{ width: `${progress}%` }}></div>
                                </div>
                            </div>
                        )}

                        {error && (
                            <div className="p-4 bg-rose-50 border border-rose-100 rounded-lg text-rose-700 text-sm font-medium flex gap-3 italic">
                                {error}
                            </div>
                        )}
                    </div>
                </div>

                <div className="space-y-6">
                    <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Inference Insights</h3>
                    {result ? (
                        <div className="card p-8 space-y-8 relative overflow-visible">
                            <div className="absolute -top-3 right-8">
                                <StatusBadge status={result.final_status} />
                            </div>

                            <div className="flex items-center justify-between">
                                <div>
                                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Combined Hazard Score</p>
                                    <p className="text-3xl font-black text-slate-900 mt-1">{(result.confidence * 100).toFixed(0)}%</p>
                                </div>
                                <div className="text-right flex flex-col items-end gap-1">
                                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Decision Source</p>
                                    <div className="flex gap-2">
                                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${result.used_ai ? 'bg-indigo-100 text-indigo-700' : 'bg-slate-100 text-slate-500'}`}>
                                            AI {result.used_ai ? 'Used' : 'Skipped'}
                                        </span>
                                        <span className="text-xs font-bold text-slate-900 bg-slate-50 px-3 py-1 rounded-md border border-slate-100 uppercase tracking-wider inline-block">{result.decision_source}</span>
                                    </div>
                                </div>
                            </div>

                            <div className="p-4 bg-slate-900 rounded-xl text-slate-100 space-y-4">
                                <div className="flex items-center gap-2">
                                    <Layers size={14} className="text-slate-400" />
                                    <span className="text-[10px] font-bold uppercase tracking-widest text-slate-500">Analysis Summary</span>
                                </div>
                                <div className="space-y-2">
                                    {result.reasons && result.reasons.map((reason: string, idx: number) => (
                                        <p key={idx} className="text-sm leading-relaxed text-slate-300 italic font-medium">- {reason}</p>
                                    ))}
                                </div>
                            </div>

                            <div className="grid grid-cols-2 gap-4">
                                <Stat label="Sampling" value="1 FPS" />
                                <Stat label="AI Status" value={result.used_ai ? "Executed" : "Skipped"} />
                                <Stat label="Hazard Probability" value={result.unsafe_probability ? `${(result.unsafe_probability * 100).toFixed(1)}%` : "N/A"} />
                                <Stat label="Audit Log" value="Active" />
                            </div>

                            <Link to={`/trace/${result.upload_id}`} className="btn-primary w-full flex items-center justify-center gap-2">
                                <Braces size={18} />
                                Open Audit Trace JSON
                            </Link>
                        </div>
                    ) : (
                        <div className="card p-12 border-dashed flex flex-col items-center justify-center text-center space-y-4">
                            <Video className="w-12 h-12 text-slate-300" strokeWidth={1} />
                            <p className="text-sm font-medium text-slate-400 max-w-[240px]">Deep inspection of video frames across multiple neural networks</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const Stat = ({ label, value }: any) => (
    <div className="p-3 bg-slate-50 border border-slate-100 rounded-lg">
        <p className="text-[8px] font-bold text-slate-400 uppercase tracking-widest mb-1">{label}</p>
        <p className="text-xs font-bold text-slate-700">{value}</p>
    </div>
);

export default VideoModeration;
