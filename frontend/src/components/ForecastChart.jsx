
import React from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Legend, ComposedChart, Line } from 'recharts';

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-gray-900/80 backdrop-blur-sm border border-primary/30 p-4 rounded-lg shadow-lg">
                <p className="text-lg font-bold text-primary">{`${new Date(label).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`}</p>
                <p className="text-xl font-semibold text-white mt-2">{`Load: ${data.load.toFixed(0)} MW`}</p>
                <hr className="my-2 border-gray-600"/>
                <p className="text-sm text-cyan-400">{`Hybrid Forecast: ${data.load.toFixed(0)} MW`}</p>
                <p className="text-sm text-teal-400">{`ARIMA Component: ${data.arima_component.toFixed(0)} MW`}</p>
                <p className="text-sm text-purple-400">{`LSTM Component: ${data.lstm_component.toFixed(0)} MW`}</p>
                <p className="text-xs text-gray-400 mt-1">{`Confidence: ${data.lower_bound.toFixed(0)}-${data.upper_bound.toFixed(0)} MW`}</p>
            </div>
        );
    }
    return null;
};

const ForecastChart = ({ data }) => {
    const formattedData = data.map(item => ({
        ...item,
        hourLabel: new Date(item.hour).getHours() + ':00',
    }));

    return (
        <div style={{ height: '280px' }}>
            <ResponsiveContainer width="100%" height="100%">
                <ComposedChart
                    data={formattedData}
                    margin={{ top: 5, right: 20, left: -10, bottom: 0 }}
                >
                    <defs>
                        <linearGradient id="colorLoad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#7df9ff" stopOpacity={0.6}/>
                            <stop offset="95%" stopColor="#7df9ff" stopOpacity={0.05}/>
                        </linearGradient>
                        <linearGradient id="colorConfidence" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="5%" stopColor="#ffffff" stopOpacity={0.1}/>
                            <stop offset="95%" stopColor="#ffffff" stopOpacity={0.0}/>
                        </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                    <XAxis 
                        dataKey="hourLabel" 
                        stroke="#9ca3af" 
                        fontSize={12}
                        tick={{ fill: '#9ca3af' }}
                        interval={2} // Show label every 3 hours
                    />
                    <YAxis 
                        stroke="#9ca3af" 
                        fontSize={12}
                        tick={{ fill: '#9ca3af' }}
                        domain={['dataMin - 200', 'dataMax + 200']}
                        label={{ value: 'Load (MW)', angle: -90, position: 'insideLeft', fill: '#9ca3af', dy: 40 }}
                    />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend verticalAlign="top" height={36} iconSize={10} wrapperStyle={{fontSize: "12px"}}/>
                    
                    {/* Confidence Interval */}
                    <Area 
                        type="monotone" 
                        dataKey="upper_bound" 
                        stackId="confidence" 
                        stroke="" 
                        fill="url(#colorConfidence)" 
                        name="95% Confidence"
                    />
                     <Area 
                        type="monotone" 
                        dataKey="lower_bound" 
                        stackId="confidence"
                        stroke="" 
                        fill="url(#colorConfidence)"
                        baseValue="dataMin"
                    />

                    {/* Main Hybrid Forecast */}
                    <Area 
                        type="monotone" 
                        dataKey="load" 
                        stroke="#7df9ff" 
                        strokeWidth={2}
                        fill="url(#colorLoad)" 
                        name="Hybrid Forecast"
                    />

                    {/* Model Components */}
                    <Line 
                        type="monotone" 
                        dataKey="arima_component" 
                        stroke="#4ecdc4" 
                        strokeWidth={2} 
                        strokeDasharray="5 5"
                        dot={false}
                        name="ARIMA"
                    />
                    <Line 
                        type="monotone" 
                        dataKey="lstm_component" 
                        stroke="#a78bfa" 
                        strokeWidth={2} 
                        strokeDasharray="5 5"
                        dot={false}
                        name="LSTM"
                    />

                    {/* Overload Threshold */}
                    <ReferenceLine 
                        y={4800} 
                        label={{ value: 'High Risk Threshold', position: 'insideTopRight', fill: '#ff3b3b', fontSize: 12, dy: -10, dx: -10 }} 
                        stroke="#ff3b3b" 
                        strokeWidth={1.5}
                        strokeDasharray="4 4"
                    />
                </ComposedChart>
            </ResponsiveContainer>
        </div>
    );
};

export default ForecastChart;
