import axios from 'axios';

// Configuração base da API
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Criar instância do axios
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para adicionar token de autenticação
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
      console.log('🔑 Token adicionado à requisição:', config.url);
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para tratar respostas e erros
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.log('🚨 Erro na API:', error.response?.status, error.response?.data);
    if (error.response?.status === 401) {
      console.log('🔒 Token inválido, limpando localStorage e redirecionando...');
      // Token expirado ou inválido
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      // Só redirecionar se não estiver já na página de login
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// Serviços de Autenticação
export const authService = {
  // Login
  login: async (credentials) => {
    const response = await api.post('/api/v1/auth/login', credentials);
    return response.data;
  },

  // Registro
  register: async (userData) => {
    const response = await api.post('/api/v1/auth/register', userData);
    return response.data;
  },

  // Logout
  logout: async () => {
    const response = await api.post('/api/v1/auth/logout');
    return response.data;
  },

  // Obter usuário atual
  getCurrentUser: async () => {
    const response = await api.get('/api/v1/auth/me');
    return response.data;
  },

  // Verificar disponibilidade de email
  checkEmail: async (email) => {
    const response = await api.get(`/api/v1/auth/check-email/${email}`);
    return response.data;
  },

  // Verificar disponibilidade de username
  checkUsername: async (username) => {
    const response = await api.get(`/api/v1/auth/check-username/${username}`);
    return response.data;
  },
};

// Serviços de Usuário
export const userService = {
  // Listar usuários (apenas superusuários)
  getUsers: async (params = {}) => {
    const response = await api.get('/api/v1/users/', { params });
    return response.data;
  },

  // Obter usuário por ID
  getUserById: async (userId) => {
    const response = await api.get(`/api/v1/users/${userId}`);
    return response.data;
  },

  // Obter perfil do usuário atual
  getMyProfile: async () => {
    const response = await api.get('/api/v1/users/me');
    return response.data;
  },

  // Atualizar perfil do usuário atual
  updateMyProfile: async (userData) => {
    const response = await api.put('/api/v1/users/me', userData);
    return response.data;
  },

  // Alterar senha
  changePassword: async (passwordData) => {
    const response = await api.post('/api/v1/users/me/change-password', passwordData);
    return response.data;
  },

  // Obter estatísticas do usuário atual
  getMyStats: async () => {
    const response = await api.get('/api/v1/users/me/stats');
    return response.data;
  },

  // Obter estatísticas de um usuário
  getUserStats: async (userId) => {
    const response = await api.get(`/api/v1/users/${userId}/stats`);
    return response.data;
  },

  // Atualizar usuário (apenas superusuários)
  updateUser: async (userId, userData) => {
    const response = await api.put(`/api/v1/users/${userId}`, userData);
    return response.data;
  },

  // Deletar usuário (apenas superusuários)
  deleteUser: async (userId) => {
    const response = await api.delete(`/api/v1/users/${userId}`);
    return response.data;
  },

  // Buscar usuários (apenas superusuários)
  searchUsers: async (query) => {
    const response = await api.get('/api/v1/users/search/', { params: { q: query } });
    return response.data;
  },
};

// Serviços de Produto
export const productService = {
  // Listar produtos
  getProducts: async (params = {}) => {
    const response = await api.get('/api/v1/products/', { params });
    return response.data;
  },

  // Obter produto por ID
  getProductById: async (productId) => {
    const response = await api.get(`/api/v1/products/${productId}`);
    return response.data;
  },

  // Criar produto
  createProduct: async (productData) => {
    const response = await api.post('/api/v1/products/', productData);
    return response.data;
  },

  // Atualizar produto
  updateProduct: async (productId, productData) => {
    const response = await api.put(`/api/v1/products/${productId}`, productData);
    return response.data;
  },

  // Deletar produto
  deleteProduct: async (productId) => {
    const response = await api.delete(`/api/v1/products/${productId}`);
    return response.data;
  },

  // Obter produtos do usuário atual
  getMyProducts: async () => {
    const response = await api.get('/api/v1/products/me/');
    return response.data;
  },

  // Obter produtos de um usuário
  getProductsByUser: async (userId) => {
    const response = await api.get(`/api/v1/products/user/${userId}`);
    return response.data;
  },

  // Obter categorias disponíveis
  getCategories: async () => {
    const response = await api.get('/api/v1/products/categories/');
    return response.data;
  },
};

// Serviços de Categoria
export const categoryService = {
  // Listar categorias
  getCategories: async (params = {}) => {
    const response = await api.get('/api/v1/categories/', { params });
    return response.data;
  },

  // Obter categoria por ID
  getCategoryById: async (categoryId) => {
    const response = await api.get(`/api/v1/categories/${categoryId}`);
    return response.data;
  },

  // Criar categoria
  createCategory: async (categoryData) => {
    const response = await api.post('/api/v1/categories/', categoryData);
    return response.data;
  },

  // Atualizar categoria
  updateCategory: async (categoryId, categoryData) => {
    const response = await api.put(`/api/v1/categories/${categoryId}`, categoryData);
    return response.data;
  },

  // Deletar categoria
  deleteCategory: async (categoryId) => {
    const response = await api.delete(`/api/v1/categories/${categoryId}`);
    return response.data;
  },

  // Obter categorias do usuário atual
  getMyCategories: async () => {
    const response = await api.get('/api/v1/categories/me/');
    return response.data;
  },
};

// Serviços de Cliente
export const customerService = {
  // Listar clientes
  getCustomers: async (params = {}) => {
    const response = await api.get('/api/v1/customers/', { params });
    return response.data;
  },

  // Obter cliente por ID
  getCustomerById: async (customerId) => {
    const response = await api.get(`/api/v1/customers/${customerId}`);
    return response.data;
  },

  // Criar cliente
  createCustomer: async (customerData) => {
    const response = await api.post('/api/v1/customers/', customerData);
    return response.data;
  },

  // Atualizar cliente
  updateCustomer: async (customerId, customerData) => {
    const response = await api.put(`/api/v1/customers/${customerId}`, customerData);
    return response.data;
  },

  // Deletar cliente
  deleteCustomer: async (customerId) => {
    const response = await api.delete(`/api/v1/customers/${customerId}`);
    return response.data;
  },

  // Obter clientes do usuário atual
  getMyCustomers: async () => {
    const response = await api.get('/api/v1/customers/me/');
    return response.data.customers;
  },
};

// Utilitários
export const apiUtils = {
  // Verificar se é erro de rede
  isNetworkError: (error) => {
    return !error.response;
  },

  // Obter mensagem de erro
  getErrorMessage: (error) => {
    if (apiUtils.isNetworkError(error)) {
      return 'Erro de conexão. Verifique sua internet.';
    }
    
    if (error.response?.data?.detail) {
      return error.response.data.detail;
    }
    
    if (error.response?.data?.message) {
      return error.response.data.message;
    }
    
    return 'Ocorreu um erro inesperado.';
  },

  // Verificar se é erro de validação
  isValidationError: (error) => {
    return error.response?.status === 422;
  },

  // Obter erros de validação
  getValidationErrors: (error) => {
    if (apiUtils.isValidationError(error)) {
      return error.response.data.detail || {};
    }
    return {};
  },
};

export default api;
