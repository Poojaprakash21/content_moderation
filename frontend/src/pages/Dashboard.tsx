import { useState, useEffect } from 'react';
import { api } from '../services/api';
import { ShieldCheck, ShieldAlert, ShieldEllipsis, Users, Activity, ExternalLink } from 'lucide-react';
import { Link } from 'react-router-dom';

const Dashboard = () => {
    const [stats, setStats] = useState<any>(null);
    const [recent, setRecent] = useState<any[]>([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchData = async () => {
            try {
                const [statsRes, uploadsRes] = await Promise.all([
                    api.getStats(),
                    api.listUploads(5)
                ]);
                setStats(statsRes.data);
                setRecent(uploadsRes.data.uploads);
            } catch (err) {
                console.error('Failed to fetch dashboard data', err);
            } finally {
                setLoading(false);
            }
        };
        fetchData();
    }, []);

    if (loading) return <div className="animate-pulse space-y-8">
        <div className="h-32 bg-slate-200 rounded-xl"></div>
        <div className="grid grid-cols-4 gap-6">
            {[1, 2, 3, 4].map(i => <div key={i} className="h-24 bg-slate-200 rounded-xl"></div>)}
        </div>
    </div>;

    return (
        <div className="space-y-8">
            <div>
                <h2 className="text-2xl font-bold text-slate-900">Platform Overview</h2>
                <p className="text-slate-500 font-medium">Monitoring real-time moderation metrics across all channels</p>
            </div>

            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatCard
                    icon={<Users className="text-blue-600" />}
                    label="Total Uploads"
                    value={stats?.total_uploads}
                    sub="All time"
                />
                <StatCard
                    icon={<ShieldCheck className="text-green-600" />}
                    label="Approved"
                    value={stats?.approved}
                    sub={`${((stats?.approved / stats?.total_uploads) * 100 || 0).toFixed(1)}% safe rate`}
                    color="green"
                />
                <StatCard
                    icon={<ShieldEllipsis className="text-amber-600" />}
                    label="Under Review"
                    value={stats?.review}
                    sub="Pending human audit"
                    color="amber"
                />
                <StatCard
                    icon={<ShieldAlert className="text-rose-600" />}
                    label="Rejected"
                    value={stats?.rejected}
                    sub={`${(stats?.rejection_rate * 100 || 0).toFixed(1)}% violation rate`}
                    color="rose"
                />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Recent Activity */}
                <div className="lg:col-span-2 space-y-4">
                    <div className="flex items-center justify-between">
                        <h3 className="text-lg font-bold text-slate-900 flex items-center gap-2">
                            <Activity size={20} className="text-brand-600" />
                            Recent Moderation
                        </h3>
                        <Link to="/history" className="text-sm font-semibold text-brand-600 hover:text-brand-700">View All History</Link>
                    </div>

                    <div className="card">
                        <table className="w-full text-left">
                            <thead>
                                <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-400 uppercase tracking-widest">
                                    <th className="px-6 py-4">ID</th>
                                    <th className="px-6 py-4">Type</th>
                                    <th className="px-6 py-4">Status</th>
                                    <th className="px-6 py-4">Source</th>
                                    <th className="px-6 py-4 text-right">Action</th>
                                </tr>
                            </thead>
                            <tbody className="divide-y divide-slate-100">
                                {recent.map((item) => (
                                    <tr key={item.id} className="hover:bg-slate-50 transition-colors group">
                                        <td className="px-6 py-4 text-sm font-semibold text-slate-900">#{item.id}</td>
                                        <td className="px-6 py-4 text-sm text-slate-500 capitalize">{item.type}</td>
                                        <td className="px-6 py-4">
                                            <StatusBadge status={item.final_status} />
                                        </td>
                                        <td className="px-6 py-4 text-sm font-medium">
                                            <div className="flex flex-wrap gap-2">
                                                <SourceBadge source={item.decision_source} />
                                                {!item.used_ai && (
                                                    <span className="px-1.5 py-0.5 bg-slate-100 text-slate-400 rounded text-[10px] font-bold uppercase tracking-tight">
                                                        AI Skipped
                                                    </span>
                                                )}
                                            </div>
                                        </td>
                                        <td className="px-6 py-4 text-right">
                                            <Link to={`/trace/${item.id}`} className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-slate-100 text-slate-600 rounded-md text-xs font-bold hover:bg-brand-600 hover:text-white transition-all">
                                                Inspect <ExternalLink size={12} />
                                            </Link>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* System Health */}
                <div className="space-y-4">
                    <h3 className="text-lg font-bold text-slate-900">System Pipeline</h3>
                    <div className="card p-6 space-y-6">
                        <HealthItem label="Rule Engine" status="Online" color="bg-green-500" />
                        <HealthItem label="AI Inference (HF)" status="Online" color="bg-green-500" />
                        <HealthItem label="AI Inference (Groq)" status="Online" color="bg-green-500" />
                        <HealthItem label="SQLite Persistence" status="Online" color="bg-green-500" />
                        <HealthItem label="Trace Storage" status="Online" color="bg-green-500" />
                    </div>
                </div>
            </div>
        </div>
    );
};

const StatCard = ({ icon, label, value, sub, color = 'blue' }: any) => {
    const bgColors: any = {
        blue: 'bg-blue-50 text-blue-600',
        green: 'bg-green-50 text-green-600',
        amber: 'bg-amber-50 text-amber-600',
        rose: 'bg-rose-50 text-rose-600',
    };
    return (
        <div className="card p-6 hover:translate-y-[-2px] transition-transform cursor-default">
            <div className="flex items-start justify-between">
                <div className={`p-3 rounded-xl ${bgColors[color]}`}>
                    {icon}
                </div>
                <div className="text-right">
                    <p className="text-2xl font-bold text-slate-900">{value?.toLocaleString() || 0}</p>
                    <p className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mt-1">{label}</p>
                </div>
            </div>
            <div className="mt-4 pt-4 border-t border-slate-100">
                <p className="text-xs font-medium text-slate-500">{sub}</p>
            </div>
        </div>
    );
};

export const StatusBadge = ({ status }: { status: string }) => {
    const styles: any = {
        approved: 'bg-green-100 text-green-700',
        review: 'bg-amber-100 text-amber-700',
        rejected: 'bg-rose-100 text-rose-700',
    };
    return (
        <span className={`px-2.5 py-1 rounded-full text-[10px] font-bold uppercase tracking-widest ${styles[status] || 'bg-slate-100 text-slate-600'}`}>
            {status}
        </span>
    );
};

export const SourceBadge = ({ source }: { source: string }) => {
    const styles: any = {
        rules: 'bg-blue-100 text-blue-700',
        ai: 'bg-purple-100 text-purple-700',
        hybrid: 'bg-indigo-100 text-indigo-700',
        rules_fallback: 'bg-amber-100 text-amber-700',
    };
    return (
        <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-widest ${styles[source] || 'bg-slate-100 text-slate-600'}`}>
            {source.replace('_', ' ')}
        </span>
    );
};

const HealthItem = ({ label, status, color }: any) => (
    <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
            <div className={`w-2 h-2 rounded-full ${color}`}></div>
            <span className="text-sm font-semibold text-slate-700">{label}</span>
        </div>
        <span className="text-xs font-bold text-slate-400 uppercase tracking-widest">{status}</span>
    </div>
);

export default Dashboard;
