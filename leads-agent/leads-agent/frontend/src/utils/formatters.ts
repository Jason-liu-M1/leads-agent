/** Formatting utility functions. */

import dayjs from 'dayjs';
import { STATUS_LABELS } from './constants';
import type { LeadStatus } from '../types';

/**
 * Format a date string for display.
 * @param dateStr - ISO date string.
 * @param format - dayjs format string.
 * @returns Formatted date string.
 */
export function formatDate(dateStr: string | null | undefined, format: string = 'YYYY-MM-DD HH:mm'): string {
  if (!dateStr) return '-';
  return dayjs(dateStr).format(format);
}

/**
 * Get the Chinese label for a lead status.
 * @param status - The lead status string.
 * @returns Chinese label.
 */
export function getStatusLabel(status: LeadStatus | string): string {
  return STATUS_LABELS[status] || status;
}

/**
 * Truncate a string to a maximum length.
 * @param str - The input string.
 * @param maxLength - Maximum character length.
 * @returns Truncated string with ellipsis if needed.
 */
export function truncate(str: string | null | undefined, maxLength: number = 100): string {
  if (!str) return '-';
  if (str.length <= maxLength) return str;
  return str.substring(0, maxLength) + '...';
}

/**
 * Format a URL for display, removing protocol.
 * @param url - The URL string.
 * @returns Formatted URL.
 */
export function formatUrl(url: string | null | undefined): string {
  if (!url) return '-';
  return url.replace(/^https?:\/\//, '').replace(/\/$/, '');
}
