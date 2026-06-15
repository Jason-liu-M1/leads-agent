/** Application constants. */

// 当前后端同时托管前端静态文件，使用相对路径避免跨域
export const API_BASE_URL = '/api/v1';

/** Lead status labels in Chinese */
export const STATUS_LABELS: Record<string, string> = {
  pending: '待处理',
  investigated: '已背调',
  contacted: '已联系',
  negotiating: '谈判中',
  closed_won: '已成交',
  closed_lost: '已流失',
};

/** Lead status colors for MUI Chip */
export const STATUS_COLORS: Record<string, 'default' | 'primary' | 'secondary' | 'error' | 'info' | 'success' | 'warning'> = {
  pending: 'default',
  investigated: 'info',
  contacted: 'primary',
  negotiating: 'warning',
  closed_won: 'success',
  closed_lost: 'error',
};

/** Email tone options */
export const TONE_OPTIONS = [
  { value: 'professional', label: '专业' },
  { value: 'friendly', label: '友好' },
  { value: 'formal', label: '正式' },
  { value: 'casual', label: '随意' },
];

/** Countries for search form */
export const COUNTRY_OPTIONS = [
  'USA',
  'UK',
  'Germany',
  'France',
  'Japan',
  'India',
  'Brazil',
  'Canada',
  'Australia',
  'Italy',
  'Spain',
  'Netherlands',
  'South Korea',
  'Mexico',
];

/** Industry options for search form */
export const INDUSTRY_OPTIONS = [
  'Technology',
  'Manufacturing',
  'Healthcare',
  'Finance',
  'Retail',
  'Energy',
  'Agriculture',
  'Automotive',
  'Construction',
  'Education',
];
