import React from 'react';
import {
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    ResponsiveContainer,
    ReferenceLine,
    Area,
    ComposedChart
} from 'recharts';

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        return (
            <div className="bg-white dark:bg-dark-100 p-3 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700">
                <p className="font-semibold text-gray-900 dark:text-gray-100">
                    {label}:00
                </p>
                <p className="text-blue-600 dark:text-blue-400">
                    Accidents: <span className="font-medium">{payload[0].value.toLocaleString()}</span>
                </p>
            </div>
        );
    }
    return null;
};

export default function HourlyChart({ data }) {
    const chartData = data.hours.map((hour, index) => ({
        hour: `${hour.toString().padStart(2, '0')}`,
        accidents: data.counts[index],
        isRushHour: [7, 8, 9, 17, 18, 19].includes(hour)
    }));

    const maxAccidents = Math.max(...data.counts);
    const peakHour = data.hours[data.counts.indexOf(maxAccidents)];
    const avgAccidents = Math.round(data.counts.reduce((a, b) => a + b, 0) / data.counts.length);

    return (
        <div className="chart-container">
            <div className="flex justify-between items-start mb-4">
                <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                        Hourly Accident Pattern
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        24-hour distribution of cycling accidents
                    </p>
                </div>
                <div className="flex gap-4 text-sm">
                    <div className="flex items-center gap-2">
                        <div className="w-3 h-3 bg-orange-400 rounded-full opacity-50" />
                        <span className="text-gray-600 dark:text-gray-400">Rush Hours</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <div className="w-3 h-3 bg-red-500 rounded-full" />
                        <span className="text-gray-600 dark:text-gray-400">Peak: {peakHour}:00</span>
                    </div>
                </div>
            </div>

            <div className="h-[350px]">
                <ResponsiveContainer width="100%" height="100%">
                    <ComposedChart data={chartData} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                        <defs>
                            <linearGradient id="colorAccidents" x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                            </linearGradient>
                        </defs>

                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />

                        <XAxis
                            dataKey="hour"
                            stroke="#6b7280"
                            tick={{ fill: '#6b7280', fontSize: 12 }}
                            tickLine={{ stroke: '#6b7280' }}
                        />

                        <YAxis
                            stroke="#6b7280"
                            tick={{ fill: '#6b7280', fontSize: 12 }}
                            tickLine={{ stroke: '#6b7280' }}
                            tickFormatter={(value) => value.toLocaleString()}
                        />

                        <Tooltip content={<CustomTooltip />} />

                        {/* Rush hour highlighting */}
                        <ReferenceLine x="07" stroke="#f59e0b" strokeDasharray="3 3" strokeOpacity={0.5} />
                        <ReferenceLine x="09" stroke="#f59e0b" strokeDasharray="3 3" strokeOpacity={0.5} />
                        <ReferenceLine x="17" stroke="#f59e0b" strokeDasharray="3 3" strokeOpacity={0.5} />
                        <ReferenceLine x="19" stroke="#f59e0b" strokeDasharray="3 3" strokeOpacity={0.5} />

                        {/* Average line */}
                        <ReferenceLine
                            y={avgAccidents}
                            stroke="#9ca3af"
                            strokeDasharray="5 5"
                            label={{ value: `Avg: ${avgAccidents}`, position: 'right', fill: '#6b7280' }}
                        />

                        <Area
                            type="monotone"
                            dataKey="accidents"
                            stroke="none"
                            fill="url(#colorAccidents)"
                        />

                        <Line
                            type="monotone"
                            dataKey="accidents"
                            stroke="#3b82f6"
                            strokeWidth={3}
                            dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                            activeDot={{ r: 6, fill: '#2563eb' }}
                            animationDuration={1000}
                        />
                    </ComposedChart>
                </ResponsiveContainer>
            </div>

            {/* Summary stats */}
            <div className="grid grid-cols-3 gap-4 mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                <div className="text-center">
                    <p className="text-2xl font-bold text-blue-600">{peakHour}:00</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Peak Hour</p>
                </div>
                <div className="text-center">
                    <p className="text-2xl font-bold text-orange-500">
                        {((chartData.filter(d => d.isRushHour).reduce((a, b) => a + b.accidents, 0) /
                            chartData.reduce((a, b) => a + b.accidents, 0)) * 100).toFixed(1)}%
                    </p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">During Rush Hours</p>
                </div>
                <div className="text-center">
                    <p className="text-2xl font-bold text-gray-700 dark:text-gray-300">{avgAccidents}</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400">Hourly Average</p>
                </div>
            </div>
        </div>
    );
}
