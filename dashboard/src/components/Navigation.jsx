import React from 'react';
import { Sun, Moon, Home, BarChart3, MapPin, Users, AlertTriangle, Settings, Download } from 'lucide-react';

const navItems = [
    { id: 'overview', label: 'Overview', icon: Home },
    { id: 'severity', label: 'Severity', icon: AlertTriangle },
    { id: 'temporal', label: 'Temporal', icon: BarChart3 },
    { id: 'geographic', label: 'Geographic', icon: MapPin },
    { id: 'demographics', label: 'Demographics', icon: Users },
    { id: 'anomalies', label: 'Anomalies', icon: AlertTriangle },
];

export default function Navigation({ activeTab, setActiveTab, isDark, toggleDarkMode }) {
    return (
        <nav className="bg-white dark:bg-dark-100 shadow-lg sticky top-0 z-50">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex items-center justify-between h-16">
                    {/* Logo */}
                    <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-blue-600 flex items-center justify-center shadow-lg">
                            <span className="text-white font-bold text-xl">🚴</span>
                        </div>
                        <div>
                            <h1 className="text-lg font-bold text-gray-900 dark:text-white">
                                Cycling Safety
                            </h1>
                            <p className="text-xs text-gray-500 dark:text-gray-400">Netherlands Analysis</p>
                        </div>
                    </div>

                    {/* Navigation Tabs */}
                    <div className="hidden md:flex items-center gap-1">
                        {navItems.map((item) => {
                            const Icon = item.icon;
                            return (
                                <button
                                    key={item.id}
                                    onClick={() => setActiveTab(item.id)}
                                    className={`tab flex items-center gap-2 ${activeTab === item.id ? 'tab-active' : ''
                                        }`}
                                >
                                    <Icon size={16} />
                                    {item.label}
                                </button>
                            );
                        })}
                    </div>

                    {/* Right side controls */}
                    <div className="flex items-center gap-3">
                        <button
                            onClick={toggleDarkMode}
                            className="p-2 rounded-lg bg-gray-100 dark:bg-dark-200 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700 transition-colors"
                            title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
                        >
                            {isDark ? <Sun size={20} /> : <Moon size={20} />}
                        </button>

                        <button
                            className="btn-primary flex items-center gap-2"
                            onClick={() => {
                                // Export functionality placeholder
                                alert('Export feature: Download report as PDF/CSV');
                            }}
                        >
                            <Download size={16} />
                            <span className="hidden sm:inline">Export</span>
                        </button>
                    </div>
                </div>

                {/* Mobile Navigation */}
                <div className="md:hidden flex overflow-x-auto pb-2 gap-1 -mx-4 px-4">
                    {navItems.map((item) => {
                        const Icon = item.icon;
                        return (
                            <button
                                key={item.id}
                                onClick={() => setActiveTab(item.id)}
                                className={`tab flex-shrink-0 flex items-center gap-2 ${activeTab === item.id ? 'tab-active' : ''
                                    }`}
                            >
                                <Icon size={16} />
                                {item.label}
                            </button>
                        );
                    })}
                </div>
            </div>
        </nav>
    );
}
