import { useState } from 'react';
import { api } from '../services/api';
import { Image as ImageIcon, X, Shield, Clock, Database, Braces } from 'lucide-react';
import { StatusBadge } from './Dashboard';
import { Link } from 'react-router-dom';

const ImageModeration = () => {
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
            const res = await api.moderateImage(file, (p) => setProgress(p));
            setResult(res.data);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Image analysis failed.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="max-w-5xl mx-auto space-y-8">
            <div>
                <h2 className="text-2xl font-bold text-slate-900">Image Moderation</h2>
                <p className="text-slate-500 font-medium tracking-tight">Multi-layered visual analysis for NSFW, objects, and hashes</p>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                {/* Upload Card */}
                <div className="space-y-6">
                    <div className="card p-8 space-y-6">
                        <div className="space-y-2 text-center">
                            <label className="text-xs font-bold text-slate-400 uppercase tracking-widest text-left block">Upload Content</label>
                            <div
                                className={`
                  border-2 border-dashed rounded-xl p-8 transition-all flex flex-col items-center justify-center min-h-[300px] gap-4 cursor-pointer
                  ${preview ? 'border-brand-500 bg-brand-50/20' : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50/50'}
                `}
                                onClick={() => !loading && document.getElementById('image-input')?.click()}
                            >
                                {preview ? (
                                    <img src={preview} className="max-h-[250px] rounded-lg shadow-sm" alt="Preview" />
                                ) : (
                                    <>
                                        <div className="p-4 bg-slate-100 rounded-full text-slate-400">
                                            <ImageIcon size={32} />
                                        </div>
                                        <div>
                                            <p className="text-sm font-bold text-slate-900">Drop image here or click to browse</p>
                                            <p className="text-xs text-slate-500 font-medium mt-1">Supports JPG, PNG, WEBP (Max 10MB)</p>
                                        </div>
                                    </>
                                )}
                                <input id="image-input" type="file" className="hidden" accept="image/*" onChange={handleFileChange} />
                            </div>
                        </div>

                        {file && !loading && !result && (
                            <div className="flex items-center gap-3">
                                <button onClick={handleUpload} className="btn-primary flex-1">Analyze Content</button>
                                <button onClick={() => { setFile(null); setPreview(null) }} className="p-2 bg-slate-100 text-slate-600 rounded-lg hover:bg-rose-100 hover:text-rose-600 transition-colors">
                                    <X size={20} />
                                </button>
                            </div>
                        )}

                        {loading && (
                            <div className="space-y-4">
                                <div className="flex items-center justify-between text-xs font-bold text-slate-400 uppercase tracking-widest">
                                    <span>Uploading to Core Pipeline...</span>
                                    <span>{progress}%</span>
                                </div>
                                <div className="h-2 bg-slate-100 rounded-full overflow-hidden">
                                    <div className="h-full bg-brand-600 transition-all duration-300" style={{ width: `${progress}%` }}></div>
                                </div>
                            </div>
                        )}

                        {error && (
                            <div className="p-4 bg-rose-50 border border-rose-100 rounded-lg text-rose-700 text-sm font-medium flex gap-3">
                                <Shield size={18} className="shrink-0" />
                                {error}
                            </div>
                        )}
                    </div>
                </div>

                {/* Results Sidebar */}
                <div className="space-y-6">
                    <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest">Analysis Result</h3>
                    {result ? (
                        <div className="space-y-6">
                            <div className="card p-8 space-y-8 relative">
                                <div className="absolute top-8 right-8">
                                    <StatusBadge status={result.final_status} />
                                </div>

                                <div>
                                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">Detection Confidence</p>
                                    <p className="text-4xl font-black text-slate-900 leading-none mt-1">{(result.confidence * 100).toFixed(1)}%</p>

                                    <div className="flex gap-2 mt-4">
                                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${result.used_ai ? 'bg-indigo-100 text-indigo-700' : 'bg-slate-100 text-slate-500'}`}>
                                            AI {result.used_ai ? 'Used' : 'Skipped'}
                                        </span>
                                        <span className="px-2 py-0.5 bg-slate-100 text-slate-700 rounded text-[10px] font-bold uppercase">
                                            {result.decision_source}
                                        </span>
                                    </div>

                                    <p className="text-xs font-bold text-slate-400 uppercase tracking-widest mt-6">Reasoning Engine</p>
                                    <div className="mt-2 space-y-2">
                                        {result.reasons && result.reasons.map((reason: string, idx: number) => (
                                            <div key={idx} className="p-3 bg-slate-50 border border-slate-100 rounded-xl">
                                                <p className="text-sm font-medium text-slate-700 leading-relaxed italic">
                                                    - {reason}
                                                </p>
                                            </div>
                                        ))}
                                    </div>
                                </div>

                                <div className="space-y-4">
                                    <DetailItem icon={<Shield className="text-indigo-500" size={16} />} label="Decision Source" value={result.decision_source.toUpperCase()} />
                                    <DetailItem icon={<Clock className="text-blue-500" size={16} />} label="AI Triggered" value={result.used_ai ? "Yes" : "No"} />
                                    <DetailItem icon={<Database className="text-emerald-500" size={16} />} label="DB Persistence" value="Saved" />
                                </div>

                                <div className="pt-6 border-t border-slate-100 flex gap-4">
                                    <Link to={`/trace/${result.upload_id}`} className="btn-secondary flex-1 flex items-center justify-center gap-2 text-xs font-bold uppercase tracking-wider">
                                        <Braces size={16} />
                                        View Trace JSON
                                    </Link>
                                </div>
                            </div>
                        </div>
                    ) : (
                        <div className="card p-12 border-dashed flex flex-col items-center justify-center text-center space-y-4 text-slate-300">
                            <ImageIcon size={48} strokeWidth={1} />
                            <p className="text-sm font-medium text-slate-400 max-w-[220px]">Upload an image for deep neural analysis and hash verification</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

const DetailItem = ({ icon, label, value }: any) => (
    <div className="flex items-center justify-between py-2 border-b border-slate-50">
        <div className="flex items-center gap-3">
            {icon}
            <span className="text-xs font-bold text-slate-400 uppercase tracking-widest">{label}</span>
        </div>
        <span className="text-xs font-bold text-slate-700">{value}</span>
    </div>
);

export default ImageModeration;
