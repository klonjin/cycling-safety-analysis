import React, { useState, useEffect } from 'react';
import Navigation from './components/Navigation';
import MetricsCard from './components/MetricsCard';
import SeverityChart from './components/SeverityChart';
import HourlyChart from './components/HourlyChart';
import LocationChart from './components/LocationChart';
import WeeklyPattern from './components/WeeklyPattern';
import AgeAnalysis from './components/AgeAnalysis';
import AnomalyPanel from './components/AnomalyPanel';
import StatisticalSummary from './components/StatisticalSummary';
import AccidentMap from './components/AccidentMap';
import { useData, useDarkMode } from './hooks/useData';
import './index.css';

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const { data, isLoading, error } = useData();
  const { isDark, toggleDarkMode } = useDarkMode();

  // Apply dark mode class on mount and changes
  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDark]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-dark-200 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="mt-4 text-gray-600 dark:text-gray-400">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-dark-200 flex items-center justify-center">
        <div className="text-center text-red-500">
          <p>Error loading data: {error.message}</p>
        </div>
      </div>
    );
  }

  const renderContent = () => {
    switch (activeTab) {
      case 'overview':
        return (
          <div className="space-y-6 animate-fade-in">
            {/* Metrics Row */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
              <MetricsCard
                title="Total Accidents"
                value={data.summary.total_accidents}
                subtitle={`${data.summary.date_range.start} - ${data.summary.date_range.end}`}
                icon="Activity"
                color="primary"
              />
              <MetricsCard
                title="Fatal Accidents"
                value={data.summary.total_fatal}
                subtitle={`${data.summary.fatality_rate}% fatality rate`}
                icon="AlertTriangle"
                color="danger"
              />
              <MetricsCard
                title="Serious Injuries"
                value={data.summary.total_serious}
                subtitle={`${data.summary.serious_injury_rate}% serious/fatal`}
                icon="TrendingUp"
                color="warning"
              />
              <MetricsCard
                title="Minor Injuries"
                value={data.summary.total_minor}
                subtitle="Lower severity incidents"
                icon="Users"
                color="success"
              />
            </div>

            {/* Charts Row 1 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SeverityChart data={data.severity_distribution} />
              <HourlyChart data={data.hourly_pattern} />
            </div>

            {/* Charts Row 2 */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <WeeklyPattern data={data.daily_pattern} />
              <LocationChart data={data.top_locations.slice(0, 10)} />
            </div>
          </div>
        );

      case 'severity':
        return (
          <div className="space-y-6 animate-fade-in">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <SeverityChart data={data.severity_distribution} />
              <StatisticalSummary data={data.statistics} />
            </div>
          </div>
        );

      case 'temporal':
        return (
          <div className="space-y-6 animate-fade-in">
            <HourlyChart data={data.hourly_pattern} />
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <WeeklyPattern data={data.daily_pattern} />
              <div className="chart-container">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-gray-100 mb-4">
                  Monthly Trend
                </h3>
                <div className="grid grid-cols-4 gap-4">
                  {data.monthly_pattern.months.map((month, index) => (
                    <div key={month} className="p-3 bg-gray-50 dark:bg-dark-200 rounded-lg text-center">
                      <p className="text-sm text-gray-500 dark:text-gray-400">{month}</p>
                      <p className="text-lg font-bold text-gray-900 dark:text-gray-100">
                        {data.monthly_pattern.counts[index].toLocaleString()}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        );

      case 'geographic':
        return (
          <div className="space-y-6 animate-fade-in">
            <AccidentMap data={data.province_data} />
            <LocationChart data={data.top_locations} />
          </div>
        );

      case 'demographics':
        return (
          <div className="space-y-6 animate-fade-in">
            <AgeAnalysis data={data.age_statistics} />
          </div>
        );

      case 'anomalies':
        return (
          <div className="space-y-6 animate-fade-in">
            <AnomalyPanel anomalies={data.anomalies} />
            <StatisticalSummary data={data.statistics} />
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-dark-200 transition-colors duration-300">
      <Navigation
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        isDark={isDark}
        toggleDarkMode={toggleDarkMode}
      />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Page Header */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white capitalize">
            {activeTab === 'overview' ? 'Dashboard Overview' : `${activeTab} Analysis`}
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Netherlands Cycling Safety Analysis • {data.summary.total_accidents.toLocaleString()} accidents analyzed
          </p>
        </div>

        {/* Content */}
        {renderContent()}

        {/* Footer */}
        <footer className="mt-12 pt-8 border-t border-gray-200 dark:border-gray-700">
          <div className="text-center text-sm text-gray-500 dark:text-gray-400">
            <p>Data Source: BRON Database • Rijkswaterstaat</p>
          </div>
        </footer>
      </main>
    </div>
  );
}

export default App;
