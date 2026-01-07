import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

const COLORS = {
    minor: '#22c55e',
    serious: '#f59e0b',
    fatal: '#ef4444'
};

const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-white dark:bg-dark-100 p-3 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700">
                <p className="font-semibold text-gray-900 dark:text-gray-100">{data.name}</p>
                <p className="text-gray-600 dark:text-gray-400">
                    Count: <span className="font-medium">{data.value.toLocaleString()}</span>
                </p>
                <p className="text-gray-600 dark:text-gray-400">
                    Percentage: <span className="font-medium">{data.percentage}%</span>
                </p>
            </div>
        );
    }
    return null;
};

export default function SeverityChart({ data }) {
    const chartData = data.labels.map((label, index) => ({
        name: label,
        value: data.values[index],
        percentage: ((data.values[index] / data.values.reduce((a, b) => a + b, 0)) * 100).toFixed(1),
        color: data.colors[index]
    }));

    const total = data.values.reduce((a, b) => a + b, 0);

    return (
        <div className="chart-container">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
                Severity Distribution
            </h3>

            <div className="flex flex-col lg:flex-row items-center gap-6">
                <div className="w-full lg:w-2/3 h-[300px]">
                    <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                            <Pie
                                data={chartData}
                                cx="50%"
                                cy="50%"
                                innerRadius={60}
                                outerRadius={100}
                                paddingAngle={5}
                                dataKey="value"
                                animationBegin={0}
                                animationDuration={800}
                            >
                                {chartData.map((entry, index) => (
                                    <Cell
                                        key={`cell-${index}`}
                                        fill={entry.color}
                                        stroke="none"
                                    />
                                ))}
                            </Pie>
                            <Tooltip content={<CustomTooltip />} />
                            <Legend
                                verticalAlign="bottom"
                                height={36}
                                formatter={(value) => (
                                    <span className="text-gray-700 dark:text-gray-300">{value}</span>
                                )}
                            />
                        </PieChart>
                    </ResponsiveContainer>
                </div>

                <div className="w-full lg:w-1/3 space-y-4">
                    {chartData.map((item, index) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-gray-50 dark:bg-dark-200 rounded-lg">
                            <div className="flex items-center gap-3">
                                <div
                                    className="w-4 h-4 rounded-full"
                                    style={{ backgroundColor: item.color }}
                                />
                                <span className="font-medium text-gray-700 dark:text-gray-300">{item.name}</span>
                            </div>
                            <div className="text-right">
                                <p className="font-semibold text-gray-900 dark:text-gray-100">
                                    {item.value.toLocaleString()}
                                </p>
                                <p className="text-sm text-gray-500">{item.percentage}%</p>
                            </div>
                        </div>
                    ))}

                    <div className="pt-4 border-t border-gray-200 dark:border-gray-700">
                        <div className="flex justify-between">
                            <span className="font-medium text-gray-600 dark:text-gray-400">Total</span>
                            <span className="font-bold text-gray-900 dark:text-gray-100">
                                {total.toLocaleString()}
                            </span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    );
}
