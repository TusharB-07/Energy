
import React from 'react';

// Mock icons - in a real app, use an icon library like react-icons
const WeatherIcon = ({ condition }) => {
    const icons = {
        hot_humid: '🥵',
        mild: '😊',
        cold: '🥶',
        stormy: '⛈️',
        heatwave: '☀️🔥',
    };
    return <span className="text-4xl">{icons[condition] || '❓'}</span>;
};

const StatChip = ({ label, value }) => (
    <div className="bg-gray-700/60 rounded-full px-3 py-1 text-center">
        <p className="text-xs text-gray-400">{label}</p>
        <p className="text-sm font-bold text-white">{value}</p>
    </div>
);

const WeatherPanel = ({ weather, condition }) => {
    // Calculate average weather conditions from the 24-hour forecast data
    const avgTemp = weather.reduce((sum, item) => sum + item.temp_celsius, 0) / weather.length;
    const avgHumidity = weather.reduce((sum, item) => sum + item.humidity_percent, 0) / weather.length;
    const maxWind = Math.max(...weather.map(item => item.wind_speed_kmh));
    const totalRain = weather.reduce((sum, item) => sum + item.rain_mm, 0);

    return (
        <div className="flex items-center gap-4">
            <div className="flex-shrink-0">
                <WeatherIcon condition={condition} />
            </div>
            <div className="flex-grow">
                <h3 className="text-lg font-semibold text-white">
                    {condition.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </h3>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 mt-2">
                    <StatChip label="Avg Temp" value={`${avgTemp.toFixed(1)}°C`} />
                    <StatChip label="Avg Humidity" value={`${avgHumidity.toFixed(0)}%`} />
                    <StatChip label="Max Wind" value={`${maxWind.toFixed(0)} km/h`} />
                    <StatChip label="Total Rain" value={`${totalRain.toFixed(1)} mm`} />
                </div>
            </div>
        </div>
    );
};

export default WeatherPanel;
