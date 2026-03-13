
import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

const riskColors = {
    LOW: '#00e5a0',    // success
    MEDIUM: '#ffb800', // warning
    HIGH: '#ff3b3b',   // danger
};

const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
        const data = payload[0].payload;
        return (
            <div className="bg-gray-900/80 backdrop-blur-sm border border-primary/30 p-3 rounded-lg shadow-lg">
                <p className="text-md font-bold text-primary">{`${new Date(data.hour).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`}</p>
                <p className={`text-lg font-semibold`} style={{ color: riskColors[data.overload_risk] }}>
                    {data.overload_risk} Risk
                </p>
                <p className="text-sm text-white">{`Load: ${data.load.toFixed(0)} MW`}</p>
                {data.is_peak && <p className="text-sm font-bold text-yellow-300 mt-1">Peak Hour</p>}
            </div>
        );
    }
    return null;
};

const RiskHeatmap = ({ data }) => {
    const formattedData = data.map(item => ({
        ...item,
        hourLabel: new Date(item.hour).getHours() + ':00',
    }));

    return (
        <div style={{ height: '220px' }}>
            <ResponsiveContainer width="100%" height="100%">
                <BarChart 
                    data={formattedData}
                    margin={{ top: 5, right: 5, left: -30, bottom: 0 }}
                    barCategoryGap="10%"
                >
                    <CartesianGrid strokeDasharray="3 3" stroke="#374151" vertical={false} />
                    <XAxis 
                        dataKey="hourLabel" 
                        stroke="#9ca3af" 
                        fontSize={12}
                        tick={{ fill: '#9ca3af' }}
                        interval={2}
                    />
                    <YAxis 
                        stroke="#9ca3af" 
                        fontSize={12}
                        tick={{ fill: '#9ca3af' }}
                    />
                    <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(125, 249, 255, 0.1)' }} />
                    <Bar dataKey="load">
                        {formattedData.map((entry, index) => (
                            <Cell 
                                key={`cell-${index}`} 
                                fill={riskColors[entry.overload_risk]} 
                                opacity={entry.is_peak ? 1 : 0.6}
                            />
                        ))}
                    </Bar>
                </BarChart>
            </ResponsiveContainer>
        </div>
    );
};

export default RiskHeatmap;
