
import React from 'react';

const colorClasses = {
    primary: 'border-primary',
    success: 'border-success',
    warning: 'border-warning',
    danger: 'border-danger',
};

const StatCard = ({ icon, label, value, subtitle, color = 'primary', pulse = false }) => {
    const borderColorClass = colorClasses[color] || colorClasses.primary;

    return (
        <div className={`bg-gray-800/50 p-5 rounded-lg border-l-4 ${borderColorClass} shadow-lg flex items-center space-x-4`}>
            {pulse && <div className={`absolute top-0 left-0 w-full h-full rounded-lg ${borderColorClass.replace('border', 'bg')} opacity-20 animate-pulse`}></div>}
            <div className="text-3xl">
                {icon}
            </div>
            <div>
                <p className="text-sm text-gray-400 font-semibold uppercase tracking-wider">{label}</p>
                <p className="text-2xl font-bold text-white">{value}</p>
                <p className="text-xs text-gray-500">{subtitle}</p>
            </div>
        </div>
    );
};

export default StatCard;
