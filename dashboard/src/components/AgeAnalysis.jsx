import React from 'react';
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    Cell
} from 'recharts';
import { Users } from 'lucide-react';

const COLORS = ['#60a5fa', '#34d399', '#fbbf24', '#fb923c', '#f87171', '#a78bfa'];

export default function AgeAnalysis({ data }) {
    const chartData = data.distribution.map((item, index) => ({
        ...item,
        fill: COLORS[index % COLORS.length]
    }));

    const CustomTooltip = ({ active, payload, label }) => {
        if (active && payload && payload.length) {
            const item = payload[0].payload;
            return (
                <div className="bg-white dark:bg-dark-100 p-3 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700">
                    <p className="font-semibold text-gray-900 dark:text-gray-100">Age: {item.range}</p>
                    <p className="text-blue-600">
                        Count: <span className="font-medium">{item.count.toLocaleString()}</span>
                    </p>
                    <p className="text-gray-600">
                        Percentage: <span className="font-medium">{item.percentage}%</span>
                    </p>
                </div>
            );
        }
        return null;
    };

    return (
        <div className="chart-container">
            <div className="flex items-center gap-2 mb-4">
                <Users className="text-purple-500" size={24} />
                <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                        Age Distribution Analysis
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        Victim demographics by age group
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Chart */}
                <div className="h-[280px]">
                    <ResponsiveContainer width="100%" height="100%">
                        <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" vertical={false} />

                            <XAxis
                                dataKey="range"
                                stroke="#6b7280"
                                tick={{ fill: '#6b7280', fontSize: 12 }}
                            />

                            <YAxis
                                stroke="#6b7280"
                                tick={{ fill: '#6b7280', fontSize: 12 }}
                                tickFormatter={(value) => value.toLocaleString()}
                            />

                            <Tooltip content={<CustomTooltip />} />

                            <Bar
                                dataKey="count"
                                radius={[8, 8, 0, 0]}
                                animationDuration={800}
                            >
                                {chartData.map((entry, index) => (
                                    <Cell key={`cell-${index}`} fill={entry.fill} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </div>

                {/* Statistics */}
                <div className="space-y-4">
                    <div className="p-4 bg-gray-50 dark:bg-dark-200 rounded-lg">
                        <h4 className="font-semibold text-gray-700 dark:text-gray-300 mb-3">
                            Overall Statistics
                        </h4>
                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <p className="text-sm text-gray-500 dark:text-gray-400">Mean Age</p>
                                <p className="text-xl font-bold text-gray-900 dark:text-gray-100">{data.mean} years</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500 dark:text-gray-400">Median Age</p>
                                <p className="text-xl font-bold text-gray-900 dark:text-gray-100">{data.median} years</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500 dark:text-gray-400">Std Deviation</p>
                                <p className="text-xl font-bold text-gray-900 dark:text-gray-100">±{data.std}</p>
                            </div>
                            <div>
                                <p className="text-sm text-gray-500 dark:text-gray-400">Range</p>
                                <p className="text-xl font-bold text-gray-900 dark:text-gray-100">{data.min}-{data.max}</p>
                            </div>
                        </div>
                    </div>

                    {/* Quartiles */}
                    <div className="p-4 bg-gray-50 dark:bg-dark-200 rounded-lg">
                        <h4 className="font-semibold text-gray-700 dark:text-gray-300 mb-3">
                            Quartile Analysis
                        </h4>
                        <div className="flex items-center justify-between">
                            <div className="text-center">
                                <p className="text-xs text-gray-500">Q1</p>
                                <p className="font-bold text-gray-900 dark:text-gray-100">{data.q1}</p>
                            </div>
                            <div className="flex-1 h-2 mx-2 bg-gradient-to-r from-green-400 via-yellow-400 to-red-400 rounded-full" />
                            <div className="text-center">
                                <p className="text-xs text-gray-500">Median</p>
                                <p className="font-bold text-gray-900 dark:text-gray-100">{data.median}</p>
                            </div>
                            <div className="flex-1 h-2 mx-2 bg-gradient-to-r from-yellow-400 via-orange-400 to-red-400 rounded-full" />
                            <div className="text-center">
                                <p className="text-xs text-gray-500">Q3</p>
                                <p className="font-bold text-gray-900 dark:text-gray-100">{data.q3}</p>
                            </div>
                        </div>
                    </div>

                    {/* By Severity */}
                    <div className="p-4 bg-gray-50 dark:bg-dark-200 rounded-lg">
                        <h4 className="font-semibold text-gray-700 dark:text-gray-300 mb-3">
                            Mean Age by Severity
                        </h4>
                        <div className="space-y-2">
                            {Object.entries(data.by_severity).map(([severity, stats]) => (
                                <div key={severity} className="flex items-center justify-between">
                                    <span className={`badge badge-${severity} capitalize`}>{severity}</span>
                                    <span className="font-medium text-gray-900 dark:text-gray-100">
                                        {stats.mean} years (Q1: {stats.q1}, Q3: {stats.q3})
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
