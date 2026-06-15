/** Lead card component — displays a single lead in the search results. */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Card,
  CardContent,
  CardActions,
  Typography,
  Button,
  Chip,
  Box,
  IconButton,
  Tooltip,
} from '@mui/material';
import LanguageIcon from '@mui/icons-material/Language';
import ExploreIcon from '@mui/icons-material/Explore';
import EmailIcon from '@mui/icons-material/Email';
import DeleteIcon from '@mui/icons-material/Delete';
import type { Lead } from '../types';
import { STATUS_LABELS, STATUS_COLORS } from '../utils/constants';
import { truncate, formatUrl } from '../utils/formatters';
import StatusBadge from './StatusBadge';

interface LeadCardProps {
  lead: Lead;
  onInvestigate?: (id: number) => void;
  onDelete?: (id: number) => void;
  investigating?: boolean;
}

const LeadCard: React.FC<LeadCardProps> = ({ lead, onInvestigate, onDelete, investigating }) => {
  const navigate = useNavigate();

  const handleViewReport = () => {
    navigate(`/leads/${lead.id}/report`);
  };

  const handleGenerateEmail = () => {
    navigate(`/leads/${lead.id}/email`);
  };

  return (
    <Card sx={{ mb: 2, '&:hover': { boxShadow: 4 }, transition: 'box-shadow 0.2s' }}>
      <CardContent>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', mb: 1 }}>
          <Typography variant="h6" component="div" sx={{ fontWeight: 'bold' }}>
            {lead.company_name}
          </Typography>
          <StatusBadge status={lead.status} />
        </Box>

        <Box sx={{ display: 'flex', gap: 1, mb: 1, flexWrap: 'wrap' }}>
          {lead.country && (
            <Chip label={lead.country} size="small" variant="outlined" />
          )}
          {lead.industry && (
            <Chip label={lead.industry} size="small" variant="outlined" color="primary" />
          )}
        </Box>

        {lead.website && (
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5, mb: 0.5 }}>
            <LanguageIcon fontSize="small" sx={{ color: 'text.secondary' }} />
            <Typography variant="body2" color="text.secondary">
              {formatUrl(lead.website)}
            </Typography>
          </Box>
        )}

        {lead.contact_name && (
          <Typography variant="body2" color="text.secondary">
            联系人: {lead.contact_name}
            {lead.contact_email && ` (${lead.contact_email})`}
          </Typography>
        )}
      </CardContent>

      <CardActions sx={{ justifyContent: 'flex-end', px: 2, pb: 1 }}>
        {lead.status === 'pending' && onInvestigate && (
          <Button
            size="small"
            variant="contained"
            startIcon={<ExploreIcon />}
            onClick={() => onInvestigate(lead.id)}
            disabled={investigating}
          >
            {investigating ? '背调中...' : '背调'}
          </Button>
        )}
        {(lead.status === 'investigated' || lead.status === 'contacted') && (
          <>
            <Button size="small" onClick={handleViewReport}>
              查看报告
            </Button>
            <Button
              size="small"
              variant="outlined"
              startIcon={<EmailIcon />}
              onClick={handleGenerateEmail}
            >
              生成开发信
            </Button>
          </>
        )}
        {onDelete && (
          <Tooltip title="删除">
            <IconButton size="small" color="error" onClick={() => onDelete(lead.id)}>
              <DeleteIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        )}
      </CardActions>
    </Card>
  );
};

export default LeadCard;
