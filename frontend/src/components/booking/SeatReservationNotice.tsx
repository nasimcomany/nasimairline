import React from 'react';
import { useLanguage } from '../../contexts/LanguageContext';

type Props = {
  className?: string;
  variant?: 'light' | 'dark' | 'card';
};

const SeatReservationNotice: React.FC<Props> = ({ className = '', variant = 'dark' }) => {
  const { t, language } = useLanguage();
  const dir = language === 'en' ? 'ltr' : 'rtl';
  const font = {
    fontFamily: 'DigiHamishe, DigiHamisheBold, sans-serif',
    direction: dir as 'ltr' | 'rtl',
  };

  const tone =
    variant === 'light'
      ? 'text-gray-700 bg-gray-50 border border-gray-200'
      : variant === 'card'
        ? 'text-amber-900 bg-amber-50 border border-amber-200'
        : 'text-blue-100 bg-white/10 border border-white/20';

  return (
    <p
      className={`rounded-lg px-4 py-3 text-sm leading-relaxed ${tone} ${className}`}
      style={font}
      role="status"
    >
      {t('booking.seatReservationUnavailable')}
    </p>
  );
};

export default SeatReservationNotice;