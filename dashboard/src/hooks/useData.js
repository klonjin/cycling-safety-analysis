import { useState, useMemo } from 'react';
import dashboardData from '../data/dashboardData';

export function useData() {
    const data = dashboardData;

    return {
        data,
        isLoading: false,
        error: null
    };
}

export function useFilters() {
    const [filters, setFilters] = useState({
        severity: ['minor', 'serious', 'fatal'],
        dateRange: { start: null, end: null },
        dayOfWeek: [],
        hourRange: { start: 0, end: 23 }
    });

    const updateFilter = (key, value) => {
        setFilters(prev => ({
            ...prev,
            [key]: value
        }));
    };

    const resetFilters = () => {
        setFilters({
            severity: ['minor', 'serious', 'fatal'],
            dateRange: { start: null, end: null },
            dayOfWeek: [],
            hourRange: { start: 0, end: 23 }
        });
    };

    return {
        filters,
        updateFilter,
        resetFilters
    };
}

export function useDarkMode() {
    const [isDark, setIsDark] = useState(() => {
        if (typeof window !== 'undefined') {
            return window.matchMedia('(prefers-color-scheme: dark)').matches;
        }
        return false;
    });

    const toggleDarkMode = () => {
        setIsDark(prev => {
            const newValue = !prev;
            if (newValue) {
                document.documentElement.classList.add('dark');
            } else {
                document.documentElement.classList.remove('dark');
            }
            return newValue;
        });
    };

    return { isDark, toggleDarkMode };
}
