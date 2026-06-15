/** Status badge component — displays a colored chip for lead/customer status. */

import React from 'react';
import { Chip } from '@mui/material';
import { STATUS_LABELS, STATUS_COLORS } from '../utils/constants';
import type { LeadStatus } from '../types';

interface StatusBadgeProps {
  status: LeadStatus | string;
}

const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const label = STATUS_LABELS[status] || status;
  const color = STATUS_COLORS[status] || 'default';

  return <Chip label={label} size="small" color={color} variant="filled" />;
};

export default StatusBadge;
