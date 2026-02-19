import { useState, useEffect } from 'react';
import { api } from '../services/api';
import { Search, Loader2, ExternalLink, Filter } from 'lucide-react';
import { Link } from 'react-router-dom';
import { StatusBadge, SourceBadge } from './Dashboard';

const HistoryPage = () => {
    const [uploads, setUploads] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);
    const [filter, setFilter] = useState('');

    useEffect(() => {
        fetchUploads();
        const interval = setInterval(fetchUploads, 10000);
        return () => clearInterval(interval);
    }, []);

    const fetchUploads = async () => {
        try {
            const res = await api.listUploads(100);
            setUploads(res.data.uploads);
        } catch (err) {
            console.error('Failed to fetch history', err);
        } finally {
            setLoading(false);
        }
    };

    const filtered = uploads.filter(u =>
        u.id.toString().includes(filter) ||
        u.type.includes(filter.toLowerCase()) ||
        u.final_status.includes(filter.toLowerCase())
    );

    return (
        <div className="space-y-8">
            <div className="flex items-center justify-between">
                <div>
                    <h2 className="text-2xl font-bold text-slate-900">Audit History</h2>
                    <p className="text-slate-500 font-medium">Full historical record of all moderation events</p>
                </div>
                <div className="flex items-center gap-3">
                    <div className="relative">
                        <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
                        <input
                            value={filter}
                            onChange={(e) => setFilter(e.target.value)}
                            placeholder="Search by ID or type..."
                            className="pl-9 pr-4 py-2 bg-white border border-slate-200 rounded-lg text-sm focus:ring-2 focus:ring-brand-500 outline-none w-64"
                        />
                    </div>
                    <button className="p-2 bg-white border border-slate-200 rounded-lg text-slate-500 hover:bg-slate-50">
                        <Filter size={18} />
                    </button>
                </div>
            </div>

            <div className="card">
                {loading ? (
                    <div className="p-12 flex flex-col items-center justify-center text-slate-400 gap-4">
                        <Loader2 className="animate-spin" size={32} />
                        <p className="text-sm font-medium">Loading history...</p>
                    </div>
                ) : (
                    <table className="w-full text-left">
                        <thead>
                            <tr className="bg-slate-50 border-b border-slate-200 text-[10px] font-bold text-slate-400 uppercase tracking-widest">
                                <th className="px-6 py-4">Upload ID</th>
                                <th className="px-6 py-4">Content Type</th>
                                <th className="px-6 py-4">Status</th>
                                <th className="px-6 py-4">AI Usage</th>
                                <th className="px-6 py-4 text-center">Confidence</th>
                                <th className="px-6 py-4">Source</th>
                                <th className="px-6 py-4">Timestamp</th>
                                <th className="px-6 py-4 text-right">Actions</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                            {filtered.map((item) => (
                                <tr key={item.id} className="hover:bg-slate-50/80 transition-colors">
                                    <td className="px-6 py-4 text-sm font-bold text-slate-900">#{item.id}</td>
                                    <td className="px-6 py-4">
                                        <span className="px-2 py-0.5 bg-slate-100 text-slate-600 rounded text-[10px] font-bold uppercase tracking-wider">
                                            {item.type}
                                        </span>
                                    </td>
                                    <td className="px-6 py-4">
                                        <StatusBadge status={item.final_status} />
                                    </td>
                                    <td className="px-6 py-4">
                                        <div className="flex flex-col gap-1">
                                            <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase w-fit ${item.used_ai ? 'bg-indigo-100 text-indigo-700' : 'bg-slate-100 text-slate-400'}`}>
                                                {item.used_ai ? 'AI Triggered' : 'AI Skipped'}
                                            </span>
                                            {!item.used_ai && (
                                                <span className="text-[9px] font-bold text-slate-400 uppercase tracking-tight">Rules Logic Applied</span>
                                            )}
                                        </div>
                                    </td>
                                    <td className="px-6 py-4 text-center text-sm font-bold text-slate-700">
                                        {item.confidence ? `${(item.confidence * 100).toFixed(0)}%` : 'N/A'}
                                    </td>
                                    <td className="px-6 py-4">
                                        <SourceBadge source={item.decision_source} />
                                    </td>
                                    <td className="px-6 py-4 text-xs font-semibold text-slate-500">
                                        {new Date(item.upload_time).toLocaleString()}
                                    </td>
                                    <td className="px-6 py-4 text-right">
                                        <Link to={`/trace/${item.id}`} className="text-brand-600 hover:text-brand-700 p-2 hover:bg-brand-50 rounded-lg inline-block">
                                            <ExternalLink size={18} />
                                        </Link>
                                    </td>
                                </tr>
                            ))}
                            {filtered.length === 0 && (
                                <tr>
                                    <td colSpan={7} className="px-6 py-12 text-center text-sm font-medium text-slate-400 italic">No records found</td>
                                </tr>
                            )}
                        </tbody>
                    </table>
                )}
            </div>
        </div>
    );
};

export default HistoryPage;
