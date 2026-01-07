import React from 'react';
import {
    AlertTriangle,
    TrendingUp,
    Users,
    MapPin,
    Calendar,
    Activity
} from 'lucide-react';

const iconMap = {
    AlertTriangle,
    TrendingUp,
    Users,
    MapPin,
    Calendar,
    Activity
};

export default function MetricsCard({
    title,
    value,
    subtitle,
    icon = 'Activity',
    trend = null,
    trendDirection = 'up',
    color = 'primary'
}) {
    const Icon = iconMap[icon] || Activity;

    const colorClasses = {
        primary: 'from-blue-500 to-blue-600',
        success: 'from-green-500 to-green-600',
        warning: 'from-yellow-500 to-orange-500',
        danger: 'from-red-500 to-red-600',
        purple: 'from-purple-500 to-purple-600'
    };

    const iconBgClasses = {
        primary: 'bg-blue-100 text-blue-600 dark:bg-blue-900 dark:text-blue-300',
        success: 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-300',
        warning: 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900 dark:text-yellow-300',
        danger: 'bg-red-100 text-red-600 dark:bg-red-900 dark:text-red-300',
        purple: 'bg-purple-100 text-purple-600 dark:bg-purple-900 dark:text-purple-300'
    };

    return (
        <div className="metric-card group">
            <div className={`p-3 rounded-xl ${iconBgClasses[color]} mb-4 transition-transform group-hover:scale-110`}>
                <Icon size={24} />
            </div>

            <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wide">
                {title}
            </h3>

            <p className={`text-4xl font-bold mt-2 bg-gradient-to-r ${colorClasses[color]} bg-clip-text text-transparent`}>
                {typeof value === 'number' ? value.toLocaleString() : value}
            </p>

            {subtitle && (
                <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                    {subtitle}
                </p>
            )}

            {trend !== null && (
                <div className={`flex items-center mt-2 text-sm ${trendDirection === 'up' ? 'text-green-600' : 'text-red-600'
                    }`}>
                    <TrendingUp size={16} className={trendDirection === 'down' ? 'rotate-180' : ''} />
                    <span className="ml-1">{trend}%</span>
                </div>
            )}
        </div>
    );
}
