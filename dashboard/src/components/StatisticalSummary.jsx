import React from 'react';
import { BarChart2, TrendingUp, CheckCircle, XCircle } from 'lucide-react';

export default function StatisticalSummary({ data }) {
    return (
        <div className="chart-container">
            <div className="flex items-center gap-2 mb-6">
                <BarChart2 className="text-indigo-500" size={24} />
                <div>
                    <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100">
                        Statistical Summary
                    </h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        Key correlations and significance tests
                    </p>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Correlations */}
                <div className="p-4 bg-gray-50 dark:bg-dark-200 rounded-lg">
                    <h4 className="font-semibold text-gray-700 dark:text-gray-300 flex items-center gap-2 mb-4">
                        <TrendingUp size={18} />
                        Key Correlations
                    </h4>

                    <div className="space-y-4">
                        {data.correlations.map((corr, index) => (
                            <div key={index} className="flex items-center justify-between">
                                <div>
                                    <p className="font-medium text-gray-900 dark:text-gray-100">
                                        {corr.var1} ↔ {corr.var2}
                                    </p>
                                    <p className="text-xs text-gray-500">
                                        {corr.correlation > 0 ? 'Positive' : 'Negative'} correlation
                                    </p>
                                </div>
                                <div className="flex items-center gap-2">
                                    <span className={`text-lg font-bold ${corr.correlation > 0 ? 'text-green-600' : 'text-red-600'
                                        }`}>
                                        {corr.correlation > 0 ? '+' : ''}{corr.correlation}
                                    </span>
                                    {corr.significant && (
                                        <CheckCircle className="text-green-500" size={16} />
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                        <div className="flex items-center gap-2 text-xs text-gray-500">
                            <CheckCircle className="text-green-500" size={14} />
                            <span>Statistically significant (p &lt; 0.05)</span>
                        </div>
                    </div>
                </div>

                {/* Statistical Tests */}
                <div className="p-4 bg-gray-50 dark:bg-dark-200 rounded-lg">
                    <h4 className="font-semibold text-gray-700 dark:text-gray-300 flex items-center gap-2 mb-4">
                        <BarChart2 size={18} />
                        Significance Tests
                    </h4>

                    <div className="space-y-4">
                        {data.tests.map((test, index) => (
                            <div key={index} className="flex items-center justify-between p-3 bg-white dark:bg-dark-100 rounded-lg">
                                <div className="flex-1">
                                    <p className="font-medium text-gray-900 dark:text-gray-100">
                                        {test.name}
                                    </p>
                                    <p className="text-xs text-gray-500">
                                        p-value: {test.pValue}
                                    </p>
                                </div>
                                <div className="flex items-center gap-2">
                                    {test.significant ? (
                                        <>
                                            <span className="text-green-600 font-medium">Significant</span>
                                            <CheckCircle className="text-green-500" size={18} />
                                        </>
                                    ) : (
                                        <>
                                            <span className="text-gray-500 font-medium">Not Significant</span>
                                            <XCircle className="text-gray-400" size={18} />
                                        </>
                                    )}
                                </div>
                            </div>
                        ))}
                    </div>

                    <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
                        <p className="text-xs text-gray-500">
                            T-tests and Chi-square tests applied to verify statistical significance
                        </p>
                    </div>
                </div>
            </div>

            {/* Interpretation */}
            <div className="mt-6 p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                <h4 className="font-semibold text-blue-800 dark:text-blue-300 mb-2">
                    Key Insights
                </h4>
                <ul className="space-y-1 text-sm text-blue-700 dark:text-blue-400">
                    <li>• Older cyclists are significantly more likely to experience severe injuries</li>
                    <li>• Rush hour periods show elevated accident rates but slightly lower severity</li>
                    <li>• Weather conditions have a measurable impact on accident outcomes</li>
                </ul>
            </div>
        </div>
    );
}
