/**
 * Utilidades de formateo para ContadorMX.
 */
const Fmt = {
    /**
     * Formatea un numero como moneda mexicana.
     */
    money(amount) {
        return new Intl.NumberFormat('es-MX', {
            style: 'currency',
            currency: 'MXN',
            minimumFractionDigits: 2,
        }).format(amount);
    },

    /**
     * Formatea un numero como porcentaje.
     */
    percent(value) {
        return `${value.toFixed(2)}%`;
    },

    /**
     * Formatea una fecha en formato largo mexicano.
     */
    dateLong(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('es-MX', {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
        });
    },

    /**
     * Formatea una fecha en formato corto.
     */
    dateShort(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('es-MX', {
            day: '2-digit',
            month: 'short',
        });
    },

    /**
     * Formatea un numero con separador de miles.
     */
    number(n) {
        return new Intl.NumberFormat('es-MX').format(n);
    },
};
