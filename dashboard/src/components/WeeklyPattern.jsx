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
import { Calendar } from 'lucide-react';

const COLORS = {
    weekday: '#3b82f6',
    weekend: '#8b5cf6'
};

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        return (
            <div className="bg-white dark:bg-dark-100 p-3 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700">
                <p className="font-semibold text-gray-900 dark:text-gray-100">{label}</p>
                <p className="text-blue-600">
                    Accidents: <span className="font-medium">{payload[0].value.toLocaleString()}</span>
                </p>
            </div>
        );
    }
    return null;
};

export default function WeeklyPattern({ data }) {
    const chartData = data.days.map((day, index) => ({
        day: day.substring(0, 3),
        fullDay: day,
        count: data.counts[index],
        isWeekend: ['Saturday', 'Sunday'].includes(day)
    }));

    const weekdayTotal = chartData.filter(d => !d.isWeekend).reduce((a, b) => a + b.count, 0);
    const weekendTotal = chartData.filter(d => d.isWeekend).reduce((a, b) => a + b.count, 0);
    const weekdayAvg = Math.round(weekdayTotal / 5);
    const weekendAvg = Math.round(weekendTotal / 2);

    return (
        <div className="chart-container">
            <div className="flex items-center gap-2 mb-4">
                <Calendar className="text-blue-500" size={24} />
                <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                        Weekly Pattern
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        Accident distribution by day of week
                    </p>
                </div>
            </div>

            <div className="h-[280px]">
                <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" vertical={false} />

                        <XAxis
                            dataKey="day"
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
                                <Cell
                                    key={`cell-${index}`}
                                    fill={entry.isWeekend ? COLORS.weekend : COLORS.weekday}
                                    opacity={entry.isWeekend ? 0.8 : 1}
                                />
                            ))}
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* Legend and stats */}
            <div className="flex justify-between items-center mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                <div className="flex gap-6">
                    <div className="flex items-center gap-2">
                        <div className="w-4 h-4 rounded" style={{ backgroundColor: COLORS.weekday }} />
                        <span className="text-sm text-gray-600 dark:text-gray-400">Weekday</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <div className="w-4 h-4 rounded" style={{ backgroundColor: COLORS.weekend }} />
                        <span className="text-sm text-gray-600 dark:text-gray-400">Weekend</span>
                    </div>
                </div>

                <div className="flex gap-6 text-sm">
                    <div>
                        <span className="text-gray-500 dark:text-gray-400">Weekday Avg: </span>
                        <span className="font-semibold text-gray-900 dark:text-gray-100">{weekdayAvg.toLocaleString()}</span>
                    </div>
                    <div>
                        <span className="text-gray-500 dark:text-gray-400">Weekend Avg: </span>
                        <span className="font-semibold text-gray-900 dark:text-gray-100">{weekendAvg.toLocaleString()}</span>
                    </div>
                </div>
            </div>
        </div>
    );
}
