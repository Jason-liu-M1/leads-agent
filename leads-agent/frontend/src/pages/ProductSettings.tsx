/** Product Settings page — manage product profiles for email generation. */

import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Grid,
  IconButton,
  Tooltip,
  Alert,
  Card,
  CardContent,
  CardActions,
  Button,
} from '@mui/material';
import EditIcon from '@mui/icons-material/Edit';
import DeleteIcon from '@mui/icons-material/Delete';
import AddIcon from '@mui/icons-material/Add';
import ProductProfileForm from '../components/ProductProfileForm';
import useSettingsStore from '../stores/settingsStore';
import type { ProductProfile, ProductProfileRequest } from '../types';

const ProductSettings: React.FC = () => {
  const { profiles, loading, error, fetchProfiles, createProfile, updateProfile, deleteProfile, clearError } =
    useSettingsStore();
  const [editingProfile, setEditingProfile] = useState<ProductProfile | null>(null);
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    fetchProfiles();
  }, [fetchProfiles]);

  const handleCreate = async (data: ProductProfileRequest) => {
    await createProfile(data);
    setShowForm(false);
  };

  const handleUpdate = async (data: ProductProfileRequest) => {
    if (editingProfile) {
      await updateProfile(editingProfile.id, data);
      setEditingProfile(null);
      setShowForm(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (window.confirm('确定要删除该产品信息吗？')) {
      await deleteProfile(id);
    }
  };

  const handleEdit = (profile: ProductProfile) => {
    setEditingProfile(profile);
    setShowForm(true);
  };

  const handleNew = () => {
    setEditingProfile(null);
    setShowForm(true);
  };

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
        <Typography variant="h5" sx={{ fontWeight: 'bold' }}>
          产品设置
        </Typography>
        <Button variant="contained" startIcon={<AddIcon />} onClick={handleNew}>
          新增产品信息
        </Button>
      </Box>

      {error && (
        <Alert severity="error" onClose={clearError} sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      {showForm && (
        <Box sx={{ mb: 3 }}>
          <ProductProfileForm
            profile={editingProfile}
            onSubmit={editingProfile ? handleUpdate : handleCreate}
            loading={loading}
          />
        </Box>
      )}

      <Grid container spacing={2}>
        {profiles.map((profile) => (
          <Grid item xs={12} md={6} key={profile.id}>
            <Card variant="outlined">
              <CardContent>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
                  <Typography variant="h6">{profile.company_name}</Typography>
                  {profile.is_default && (
                    <Typography variant="caption" color="primary" sx={{ fontWeight: 'bold' }}>
                      默认
                    </Typography>
                  )}
                </Box>
                {profile.description && (
                  <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
                    {profile.description}
                  </Typography>
                )}
                {profile.main_products && (
                  <Typography variant="body2">
                    <strong>主营产品:</strong> {profile.main_products}
                  </Typography>
                )}
                {profile.advantages && (
                  <Typography variant="body2">
                    <strong>核心优势:</strong> {profile.advantages}
                  </Typography>
                )}
                {profile.target_markets && (
                  <Typography variant="body2">
                    <strong>目标市场:</strong> {profile.target_markets}
                  </Typography>
                )}
              </CardContent>
              <CardActions>
                <Tooltip title="编辑">
                  <IconButton size="small" onClick={() => handleEdit(profile)}>
                    <EditIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
                <Tooltip title="删除">
                  <IconButton size="small" color="error" onClick={() => handleDelete(profile.id)}>
                    <DeleteIcon fontSize="small" />
                  </IconButton>
                </Tooltip>
              </CardActions>
            </Card>
          </Grid>
        ))}
      </Grid>

      {profiles.length === 0 && !showForm && (
        <Box sx={{ textAlign: 'center', py: 8 }}>
          <Typography color="text.secondary">
            暂无产品信息，请点击"新增产品信息"按钮添加
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default ProductSettings;
