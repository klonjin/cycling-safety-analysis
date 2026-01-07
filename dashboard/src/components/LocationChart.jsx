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
import { MapPin } from 'lucide-react';

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-white dark:bg-dark-100 p-3 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700">
                <p className="font-semibold text-gray-900 dark:text-gray-100">{label}</p>
                <p className="text-blue-600">
                    Accidents: <span className="font-medium">{data.count.toLocaleString()}</span>
                </p>
                {data.fatality_rate && (
                    <p className="text-red-500">
                        Fatality Rate: <span className="font-medium">{data.fatality_rate}%</span>
                    </p>
                )}
            </div>
        );
    }
    return null;
};

export default function LocationChart({ data }) {
    const chartData = data.map((item, index) => ({
        ...item,
        shortName: item.name.length > 20 ? item.name.substring(0, 17) + '...' : item.name,
        rank: index + 1
    }));

    const maxCount = Math.max(...data.map(d => d.count));

    const getBarColor = (count) => {
        const ratio = count / maxCount;
        if (ratio > 0.8) return '#ef4444';
        if (ratio > 0.5) return '#f59e0b';
        return '#3b82f6';
    };

    return (
        <div className="chart-container">
            <div className="flex items-center gap-2 mb-4">
                <MapPin className="text-red-500" size={24} />
                <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                        Geographic Hotspots
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        Top 15 Most Dangerous Locations
                    </p>
                </div>
            </div>

            <div className="h-[450px]">
                <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                        data={chartData}
                        layout="vertical"
                        margin={{ top: 5, right: 30, left: 20, bottom: 5 }}
                    >
                        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" horizontal={true} vertical={false} />

                        <XAxis
                            type="number"
                            stroke="#6b7280"
                            tick={{ fill: '#6b7280', fontSize: 12 }}
                            tickFormatter={(value) => value.toLocaleString()}
                        />

                        <YAxis
                            type="category"
                            dataKey="shortName"
                            stroke="#6b7280"
                            tick={{ fill: '#6b7280', fontSize: 11 }}
                            width={150}
                        />

                        <Tooltip content={<CustomTooltip />} />

                        <Bar
                            dataKey="count"
                            radius={[0, 4, 4, 0]}
                            animationDuration={800}
                        >
                            {chartData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={getBarColor(entry.count)} />
                            ))}
                        </Bar>
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* Top 3 highlight */}
            <div className="grid grid-cols-3 gap-4 mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                {chartData.slice(0, 3).map((location, index) => (
                    <div key={index} className="p-3 bg-gray-50 dark:bg-dark-200 rounded-lg">
                        <div className="flex items-center gap-2">
                            <span className={`w-6 h-6 rounded-full flex items-center justify-center text-white text-sm font-bold ${index === 0 ? 'bg-red-500' : index === 1 ? 'bg-orange-500' : 'bg-yellow-500'
                                }`}>
                                {index + 1}
                            </span>
                            <span className="text-sm font-medium text-gray-700 dark:text-gray-300 truncate">
                                {location.name}
                            </span>
                        </div>
                        <p className="text-lg font-bold text-gray-900 dark:text-gray-100 mt-2">
                            {location.count.toLocaleString()}
                        </p>
                        <p className="text-xs text-gray-500">accidents</p>
                    </div>
                ))}
            </div>
        </div>
    );
}
