// Contact details, hours and global settings of the clinic.
export const clinic = {
  name: 'Стоматпрофі',
  latinName: 'Stomatprofy',
  legal: 'Стоматологічна клініка «Стоматпрофі»',
  founded: 1995,
  city: 'Львів',
  street: 'вул. Дорошенка, 31',
  postal: '79000',
  addressFull: 'м. Львів, вул. Дорошенка, 31',
  geo: { lat: 49.838540771481775, lng: 24.02205017652126 },
  phones: [
    { label: '+38 (032) 261-37-39', href: 'tel:+380322613739', note: 'Міський' },
    { label: '+38 (099) 488-37-35', href: 'tel:+380994883735', note: 'Мобільний, Viber, Telegram' },
  ],
  email: 'komanda@stomatprofy.com.ua',
  messengers: {
    viber: 'viber://chat?number=%2B380994883735',
    telegram: 'https://t.me/+380994883735',
  },
  socials: {
    instagram: 'https://www.instagram.com/stomatprofy.com.ua',
    facebook: 'https://www.facebook.com/stomatprofy.com.ua',
  },
  route: 'https://www.google.com/maps/dir/?api=1&destination=%D0%A1%D1%82%D0%BE%D0%BC%D0%B0%D1%82%D0%BF%D1%80%D0%BE%D1%84%D1%96,+%D0%94%D0%BE%D1%80%D0%BE%D1%88%D0%B5%D0%BD%D0%BA%D0%B0+31,+%D0%9B%D1%8C%D0%B2%D1%96%D0%B2',
  mapsPlace: 'https://maps.google.com/?cid=16768227777563508467',
  mapEmbed:
    'https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3172.9535501640335!2d24.02205017652126!3d49.838540771481775!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x473add71d378db37%3A0xe8b4b6526282bef3!2sStomatolohichna%20Klinika%20Stomatprofi!5e0!3m2!1suk!2sua!4v1752680327946!5m2!1suk!2sua',
  // 0 = Sunday ... 6 = Saturday; times in Europe/Kyiv
  hours: [
    { days: 'Пн–Пт', time: '09:00–20:00' },
    { days: 'Сб', time: '10:00–15:00' },
    { days: 'Нд', time: 'вихідний' },
  ],
  schedule: { 1: [9, 20], 2: [9, 20], 3: [9, 20], 4: [9, 20], 5: [9, 20], 6: [10, 15] } as Record<number, [number, number]>,
  xrayHours: 'Пн–Пт: 10:00–19:00',
  insurers: ['УНІКА', 'Українська страхова група', 'Альфа Страхування'],
};

export const yearsOfWork = () => new Date().getFullYear() - clinic.founded;

// Where the booking form is sent. Set PUBLIC_FORM_ENDPOINT at build time
// (e.g. a Formspree / Basin / own API URL that accepts JSON POST).
// When empty, the form falls back to opening an e-mail draft.
export const FORM_ENDPOINT: string = import.meta.env.PUBLIC_FORM_ENDPOINT ?? '';

export const nav = [
  { label: 'Послуги', href: '/napriamky/', mega: 'services' as const },
  { label: 'Лікарі', href: '/spetsialisty/' },
  { label: 'Ціни', href: '/finansy/tsiny/' },
  { label: 'Результати', href: '/cases/' },
  {
    label: 'Про клініку',
    href: '/pro-kliniku/',
    children: [
      { label: 'Про клініку', href: '/pro-kliniku/', note: 'Філософія, історія, технології' },
      { label: 'Прогноз лікування', href: '/finansy/prohnoz/', note: 'Гарантії та підтримка результату' },
      { label: 'Фотогалерея', href: '/photogallery/', note: 'Команда, кабінети, робочі моменти' },
      { label: 'Асистенти', href: '/spetsialisty/#asystenty', note: 'Люди, що допомагають лікарям' },
    ],
  },
  { label: 'Контакти', href: '/kontakty/' },
];
