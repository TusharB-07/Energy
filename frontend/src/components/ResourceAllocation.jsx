
import React from 'react';

const AllocationCard = ({ title, percentage, mw, color, recommendation }) => (
    <div className="bg-gray-900/50 p-4 rounded-lg">
        <h4 className="font-semibold text-gray-300">{title}</h4>
        <div className="flex items-baseline space-x-2 mt-1">
            <p className="text-2xl font-bold" style={{ color }}>{percentage}%</p>
            <p className="text-gray-400 font-mono">{mw} MW</p>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-1.5 mt-3">
            <div className="h-1.5 rounded-full" style={{ width: `${percentage}%`, backgroundColor: color }}></div>
        </div>
        <p className="text-xs text-gray-500 mt-2 h-8">{recommendation}</p>
    </div>
);

const ResourceAllocation = ({ allocation }) => {
    return (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <AllocationCard 
                title="Baseload Power"
                percentage={allocation.baseload_pct}
                mw={allocation.baseload_mw}
                color="#4ecdc4" // ARIMA color
                recommendation="Maintain stable output from nuclear and coal plants."
            />
            <AllocationCard 
                title="Renewables (Wind/Solar)"
                percentage={allocation.renewable_pct}
                mw={allocation.renewable_mw}
                color="#00e5a0" // Success color
                recommendation="Maximize generation based on weather conditions."
            />
            <AllocationCard 
                title="Peaker Plants"
                percentage={allocation.peaker_pct}
                mw={allocation.peaker_mw}
                color="#ffb800" // Warning color
                recommendation="Prepare gas turbines for dispatch during peak hours."
            />
            <AllocationCard 
                title="Battery Reserve"
                percentage={allocation.reserve_pct}
                mw={allocation.reserve_mw}
                color="#a78bfa" // LSTM color
                recommendation="Charge during low demand, discharge to mitigate peak load."
            />
        </div>
    );
};

export default ResourceAllocation;
