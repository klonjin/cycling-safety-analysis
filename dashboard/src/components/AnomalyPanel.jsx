import React from 'react';
import { AlertTriangle, AlertCircle, Info, ChevronRight } from 'lucide-react';

const severityConfig = {
    critical: {
        icon: AlertTriangle,
        bgColor: 'bg-red-50 dark:bg-red-900/30',
        borderColor: 'border-l-red-500',
        iconColor: 'text-red-500',
        badgeColor: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
    },
    high: {
        icon: AlertCircle,
        bgColor: 'bg-orange-50 dark:bg-orange-900/30',
        borderColor: 'border-l-orange-500',
        iconColor: 'text-orange-500',
        badgeColor: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200'
    },
    medium: {
        icon: Info,
        bgColor: 'bg-yellow-50 dark:bg-yellow-900/30',
        borderColor: 'border-l-yellow-500',
        iconColor: 'text-yellow-500',
        badgeColor: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200'
    }
};

function AnomalyItem({ anomaly }) {
    const config = severityConfig[anomaly.severity] || severityConfig.medium;
    const Icon = config.icon;

    return (
        <div className={`p-4 rounded-lg border-l-4 ${config.bgColor} ${config.borderColor} transition-all duration-200 hover:shadow-md cursor-pointer group`}>
            <div className="flex items-start justify-between">
                <div className="flex items-start gap-3">
                    <Icon className={`${config.iconColor} mt-0.5`} size={20} />
                    <div>
                        <div className="flex items-center gap-2 mb-1">
                            <span className={`badge ${config.badgeColor}`}>
                                {anomaly.type}
                            </span>
                            <span className={`badge ${config.badgeColor}`}>
                                {anomaly.severity.toUpperCase()}
                            </span>
                        </div>
                        <h4 className="font-semibold text-gray-900 dark:text-gray-100">
                            {anomaly.location}
                        </h4>
                        <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                            {anomaly.description}
                        </p>
                        {anomaly.recommendation && (
                            <p className="text-sm text-blue-600 dark:text-blue-400 mt-2 flex items-center gap-1">
                                <span className="font-medium">Recommendation:</span>
                                {anomaly.recommendation}
                            </p>
                        )}
                    </div>
                </div>

                <div className="flex flex-col items-end gap-2">
                    <div className="text-right">
                        <p className="text-2xl font-bold text-gray-900 dark:text-gray-100">
                            {anomaly.risk_ratio}x
                        </p>
                        <p className="text-xs text-gray-500">risk ratio</p>
                    </div>
                    <ChevronRight
                        className="text-gray-400 group-hover:text-gray-600 dark:group-hover:text-gray-300 transition-colors"
                        size={20}
                    />
                </div>
            </div>
        </div>
    );
}

export default function AnomalyPanel({ anomalies }) {
    const criticalCount = anomalies.filter(a => a.severity === 'critical').length;
    const highCount = anomalies.filter(a => a.severity === 'high').length;
    const mediumCount = anomalies.filter(a => a.severity === 'medium').length;

    return (
        <div className="chart-container">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                    <AlertTriangle className="text-red-500" size={24} />
                    <div>
                        <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                            Anomaly Detection Results
                        </h3>
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                            Statistical outliers and risk patterns
                        </p>
                    </div>
                </div>

                <div className="flex gap-2">
                    {criticalCount > 0 && (
                        <span className="badge bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200">
                            {criticalCount} Critical
                        </span>
                    )}
                    {highCount > 0 && (
                        <span className="badge bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200">
                            {highCount} High
                        </span>
                    )}
                    {mediumCount > 0 && (
                        <span className="badge bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200">
                            {mediumCount} Medium
                        </span>
                    )}
                </div>
            </div>

            <div className="space-y-3 max-h-[500px] overflow-y-auto pr-2">
                {anomalies.map((anomaly) => (
                    <AnomalyItem key={anomaly.id} anomaly={anomaly} />
                ))}
            </div>

            <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                <p className="text-sm text-gray-500 dark:text-gray-400">
                    <strong>{anomalies.length}</strong> anomalies detected using 7 statistical methods
                </p>
            </div>
        </div>
    );
}
