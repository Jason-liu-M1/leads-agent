/** Product profile form component. */

import React, { useState, useEffect } from 'react';
import {
  Box,
  TextField,
  Button,
  Switch,
  FormControlLabel,
  Typography,
  Paper,
  Alert,
} from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import type { ProductProfile, ProductProfileRequest } from '../types';

interface ProductProfileFormProps {
  profile?: ProductProfile | null;
  onSubmit: (data: ProductProfileRequest) => void;
  loading?: boolean;
}

const ProductProfileForm: React.FC<ProductProfileFormProps> = ({ profile, onSubmit, loading }) => {
  const [companyName, setCompanyName] = useState('');
  const [description, setDescription] = useState('');
  const [mainProducts, setMainProducts] = useState('');
  const [advantages, setAdvantages] = useState('');
  const [targetMarkets, setTargetMarkets] = useState('');
  const [isDefault, setIsDefault] = useState(false);

  useEffect(() => {
    if (profile) {
      setCompanyName(profile.company_name);
      setDescription(profile.description || '');
      setMainProducts(profile.main_products || '');
      setAdvantages(profile.advantages || '');
      setTargetMarkets(profile.target_markets || '');
      setIsDefault(profile.is_default);
    }
  }, [profile]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit({
      company_name: companyName,
      description: description || undefined,
      main_products: mainProducts || undefined,
      advantages: advantages || undefined,
      target_markets: targetMarkets || undefined,
      is_default: isDefault,
    });
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" sx={{ mb: 2 }}>
        {profile ? '编辑产品信息' : '新增产品信息'}
      </Typography>

      <form onSubmit={handleSubmit}>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          <TextField
            required
            label="公司名称"
            value={companyName}
            onChange={(e) => setCompanyName(e.target.value)}
            size="small"
            fullWidth
          />

          <TextField
            label="公司描述"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            multiline
            rows={3}
            fullWidth
            size="small"
          />

          <TextField
            label="主营产品"
            value={mainProducts}
            onChange={(e) => setMainProducts(e.target.value)}
            multiline
            rows={2}
            fullWidth
            size="small"
            placeholder="例如：LED灯具、太阳能板、电子元器件..."
          />

          <TextField
            label="核心优势"
            value={advantages}
            onChange={(e) => setAdvantages(e.target.value)}
            multiline
            rows={2}
            fullWidth
            size="small"
            placeholder="例如：10年出口经验、ISO认证、价格优势..."
          />

          <TextField
            label="目标市场"
            value={targetMarkets}
            onChange={(e) => setTargetMarkets(e.target.value)}
            multiline
            rows={2}
            fullWidth
            size="small"
            placeholder="例如：北美、欧洲、东南亚..."
          />

          <FormControlLabel
            control={<Switch checked={isDefault} onChange={(e) => setIsDefault(e.target.checked)} />}
            label="设为默认产品信息"
          />

          <Button
            type="submit"
            variant="contained"
            startIcon={<SaveIcon />}
            disabled={loading}
            sx={{ alignSelf: 'flex-start' }}
          >
            {profile ? '更新' : '创建'}
          </Button>
        </Box>
      </form>
    </Paper>
  );
};

export default ProductProfileForm;
