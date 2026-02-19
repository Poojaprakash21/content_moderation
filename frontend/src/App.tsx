import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import { LayoutDashboard, MessageSquare, Image, Video, History, Shield } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import TextModeration from './pages/TextModeration';
import ImageModeration from './pages/ImageModeration';
import VideoModeration from './pages/VideoModeration';
import HistoryPage from './pages/History';
import TraceView from './pages/TraceView';

const App = () => {
    return (
        <Router>
            <div className="flex min-h-screen bg-slate-50">
                {/* Sidebar */}
                <aside className="w-64 border-r border-slate-200 bg-white sticky top-0 h-screen overflow-y-auto">
                    <div className="p-6 border-b border-slate-100 flex items-center gap-3">
                        <div className="p-2 bg-brand-600 rounded-lg">
                            <Shield className="w-6 h-6 text-white" />
                        </div>
                        <div>
                            <h1 className="font-bold text-slate-900 leading-tight">CivicPulse</h1>
                            <p className="text-xs text-slate-500 font-medium tracking-wide">MODERATOR PANEL</p>
                        </div>
                    </div>

                    <nav className="p-4 space-y-1">
                        <NavItem to="/" icon={<LayoutDashboard size={20} />} label="Dashboard" />
                        <div className="px-3 pt-6 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">Tools</div>
                        <NavItem to="/text" icon={<MessageSquare size={20} />} label="Text Moderation" />
                        <NavItem to="/image" icon={<Image size={20} />} label="Image Moderation" />
                        <NavItem to="/video" icon={<Video size={20} />} label="Video Moderation" />
                        <div className="px-3 pt-6 pb-2 text-[10px] font-bold text-slate-400 uppercase tracking-widest">Inspect</div>
                        <NavItem to="/history" icon={<History size={20} />} label="Audit History" />
                    </nav>
                </aside>

                {/* Main Content */}
                <main className="flex-1 overflow-y-auto">
                    <header className="h-16 bg-white border-b border-slate-200 px-8 flex items-center justify-between sticky top-0 z-10">
                        <div className="flex items-center gap-4">
                            <div className="flex items-center gap-2">
                                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                                <span className="text-xs font-semibold text-slate-600 uppercase tracking-wider">System Online</span>
                            </div>
                        </div>
                        <div className="flex items-center gap-4">
                            <div className="text-right">
                                <p className="text-sm font-medium text-slate-900">Platform Staff</p>
                                <p className="text-xs text-slate-500 font-medium">Internal Dashboard</p>
                            </div>
                            <div className="w-10 h-10 bg-slate-100 rounded-full border border-slate-200 flex items-center justify-center text-slate-400 font-bold">
                                AD
                            </div>
                        </div>
                    </header>

                    <div className="p-8">
                        <Routes>
                            <Route path="/" element={<Dashboard />} />
                            <Route path="/text" element={<TextModeration />} />
                            <Route path="/image" element={<ImageModeration />} />
                            <Route path="/video" element={<VideoModeration />} />
                            <Route path="/history" element={<HistoryPage />} />
                            <Route path="/trace/:id" element={<TraceView />} />
                        </Routes>
                    </div>
                </main>
            </div>
        </Router>
    );
};

const NavItem = ({ to, icon, label }: { to: string, icon: React.ReactNode, label: string }) => (
    <NavLink
        to={to}
        className={({ isActive }) => `
      flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all
      ${isActive
                ? 'bg-brand-50 text-brand-700 shadow-sm border border-brand-100'
                : 'text-slate-600 hover:bg-slate-50 hover:text-slate-900'}
    `}
    >
        <span className={to === window.location.pathname ? 'text-brand-600' : 'text-slate-400'}>
            {icon}
        </span>
        {label}
    </NavLink>
);

export default App;
