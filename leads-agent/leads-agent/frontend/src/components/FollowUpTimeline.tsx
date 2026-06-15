/** Follow-up timeline component — displays follow-up history as a timeline. */

import React from 'react';
import {
  Box,
  Typography,
  Chip,
  Button,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
} from '@mui/material';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ScheduleIcon from '@mui/icons-material/Schedule';
import type { FollowUp } from '../types';
import { formatDate } from '../utils/formatters';

interface FollowUpTimelineProps {
  followUps: FollowUp[];
  onMarkComplete?: (id: number) => void;
  onDelete?: (id: number) => void;
}

const FollowUpTimeline: React.FC<FollowUpTimelineProps> = ({ followUps, onMarkComplete, onDelete }) => {
  if (followUps.length === 0) {
    return (
      <Box sx={{ textAlign: 'center', py: 4 }}>
        <Typography color="text.secondary">暂无跟进记录</Typography>
      </Box>
    );
  }

  return (
    <List>
      {followUps.map((fu, index) => (
        <React.Fragment key={fu.id}>
          <ListItem
            sx={{ alignItems: 'flex-start' }}
            secondaryAction={
              !fu.is_completed && onMarkComplete ? (
                <Button size="small" onClick={() => onMarkComplete(fu.id)}>
                  标记完成
                </Button>
              ) : undefined
            }
          >
            <ListItemIcon sx={{ minWidth: 36, mt: 0.5 }}>
              {fu.is_completed ? (
                <CheckCircleIcon color="success" fontSize="small" />
              ) : (
                <ScheduleIcon color="primary" fontSize="small" />
              )}
            </ListItemIcon>
            <ListItemText
              primary={
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  <Typography variant="body2">{fu.note || '跟进提醒'}</Typography>
                  {fu.is_completed ? (
                    <Chip label="已完成" size="small" color="success" variant="outlined" />
                  ) : (
                    <Chip label="待跟进" size="small" color="primary" variant="outlined" />
                  )}
                </Box>
              }
              secondary={formatDate(fu.scheduled_at, 'MM-DD HH:mm')}
            />
          </ListItem>
          {index < followUps.length - 1 && <Divider variant="inset" component="li" />}
        </React.Fragment>
      ))}
    </List>
  );
};

export default FollowUpTimeline;
