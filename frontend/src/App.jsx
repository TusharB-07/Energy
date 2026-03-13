
import React, { useState, useMemo } from 'react';
import useForecast from './hooks/useForecast';

// Import Components
import ForecastChart from './components/ForecastChart';
import RiskHeatmap from './components/RiskHeatmap';
import StatCard from './components/StatCard';
import WeatherPanel from './components/WeatherPanel';
import HourlyTable from './components/HourlyTable';
import ModelAccuracy from './components/ModelAccuracy';
import ResourceAllocation from './components/ResourceAllocation';

// Import Icons (example, you might use a library like react-icons)
const PowerIcon = () => '⚡️';
const PeakIcon = () => '🏔️';
const CalendarIcon = () => '🗓️';
const AlertIcon = () => '⚠️';

const App = () => {
    const [weatherCondition, setWeatherCondition] = useState('mild');
    const [isWeekend, setIsWeekend] = useState(false);

    const requestBody = useMemo(() => ({
        weather_condition: weatherCondition,
        is_weekend: isWeekend,
    }), [weatherCondition, isWeekend]);

    const { data, loading, error, retry } = useForecast(requestBody);

    const weatherConditions = ["mild", "hot_humid", "cold", "stormy", "heatwave"];

    const renderSkeleton = () => (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 animate-pulse">
            {[...Array(8)].map((_, i) => (
                <div key={i} className="bg-gray-700/50 rounded-lg h-32"></div>
            ))}
        </div>
    );

    const renderError = () => (
        <div className="text-center py-20 bg-gray-800/50 rounded-lg">
            <h3 className="text-2xl text-danger mb-4">Failed to Load Forecast</h3>
            <p className="text-gray-400 mb-6">Could not connect to the forecasting service.</p>
            <button
                onClick={retry}
                className="px-6 py-2 bg-primary text-background font-bold rounded-lg hover:bg-cyan-300 transition-colors"
            >
                Retry
            </button>
        </div>
    );

    return (
        <div className="bg-background text-white min-h-screen p-4 sm:p-6 lg:p-8">
            <header className="mb-8">
                <h1 className="text-4xl font-bold text-primary tracking-wider">Predictive Energy Forecasting</h1>
                <p className="text-gray-400 mt-2">AI-powered smart grid optimization dashboard</p>
            </header>

            <div className="bg-gray-800/30 p-4 rounded-lg mb-8 shadow-lg">
                <div className="flex flex-wrap items-center gap-4">
                    <div className="flex-grow">
                        <h3 className="text-lg font-semibold mb-2 text-gray-300">Weather Scenario</h3>
                        <div className="flex flex-wrap gap-2">
                            {weatherConditions.map(cond => (
                                <button
                                    key={cond}
                                    onClick={() => setWeatherCondition(cond)}
                                    className={`px-4 py-1.5 text-sm font-semibold rounded-full transition-all ${weatherCondition === cond ? 'bg-primary text-background shadow-lg' : 'bg-gray-700 hover:bg-gray-600'}`}
                                >
                                    {cond.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                                </button>
                            ))}
                        </div>
                    </div>
                    <div className="flex items-center gap-3 bg-gray-700/50 p-3 rounded-lg">
                        <span className="font-semibold text-gray-300">Day Type</span>
                        <button
                            onClick={() => setIsWeekend(!isWeekend)}
                            className="px-4 py-1.5 rounded-full font-semibold text-sm"
                            style={{ backgroundColor: isWeekend ? '#ffb800' : '#00e5a0', color: '#060c1a' }}
                        >
                            {isWeekend ? 'Weekend' : 'Weekday'}
                        </button>
                    </div>
                </div>
            </div>

            {loading ? renderSkeleton() : error ? renderError() : data && (
                <main>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
                        <StatCard icon={<PowerIcon />} label="Total Demand" value={`${data.summary.total_demand_gwh} GWh`} subtitle="Next 24 hours" color="primary" />
                        <StatCard icon={<PeakIcon />} label="Peak Load" value={`${data.summary.peak_load_mw} MW`} subtitle={`at ${new Date(data.summary.peak_hour).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`} color="danger" pulse={data.summary.overall_risk === 'HIGH'} />
                        <StatCard icon={<CalendarIcon />} label="Peak Hours" value={data.summary.peak_hour_count} subtitle="Hours above 93% max" color="warning" />
                        <StatCard icon={<AlertIcon />} label="Overall Risk" value={data.summary.overall_risk} subtitle="System overload potential" color={data.summary.overall_risk === 'HIGH' ? 'danger' : data.summary.overall_risk === 'MEDIUM' ? 'warning' : 'success'} />
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                        <div className="lg:col-span-2 bg-gray-800/30 p-4 rounded-lg shadow-lg">
                            <h2 className="text-2xl font-semibold mb-4 text-gray-200">24-Hour Load Forecast</h2>
                            <ForecastChart data={data.hourly_forecast} />
                        </div>
                        <div className="bg-gray-800/30 p-4 rounded-lg shadow-lg">
                            <h2 className="text-2xl font-semibold mb-4 text-gray-200">Overload Risk</h2>
                            <RiskHeatmap data={data.hourly_forecast} />
                        </div>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-5 gap-6 mt-6">
                        <div className="lg:col-span-3 bg-gray-800/30 p-4 rounded-lg shadow-lg">
                            <h2 className="text-2xl font-semibold mb-4 text-gray-200">Hourly Breakdown</h2>
                            <HourlyTable data={data.hourly_forecast} />
                        </div>
                        <div className="lg:col-span-2 space-y-6">
                            <div className="bg-gray-800/30 p-4 rounded-lg shadow-lg">
                                <h2 className="text-xl font-semibold mb-3 text-gray-200">Model Performance</h2>
                                <ModelAccuracy accuracy={data.model_accuracy} />
                            </div>
                            <div className="bg-gray-800/30 p-4 rounded-lg shadow-lg">
                                <h2 className="text-xl font-semibold mb-3 text-gray-200">Weather Outlook</h2>
                                <WeatherPanel weather={data.weather} condition={weatherCondition} />
                            </div>
                        </div>
                    </div>
                    
                    <div className="mt-6 bg-gray-800/30 p-4 rounded-lg shadow-lg">
                        <h2 className="text-2xl font-semibold mb-4 text-gray-200">Recommended Grid Allocation</h2>
                        <ResourceAllocation allocation={data.grid_allocation} />
                    </div>

                </main>
            )}
        </div>
    );
};

export default App;
