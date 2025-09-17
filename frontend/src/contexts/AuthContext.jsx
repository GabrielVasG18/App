import React, { createContext, useContext, useReducer, useEffect, useState } from 'react';
import { authService, apiUtils } from '../services/api';

// Estados iniciais
const initialState = {
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,
};

// Tipos de ações
const AUTH_ACTIONS = {
  LOGIN_START: 'LOGIN_START',
  LOGIN_SUCCESS: 'LOGIN_SUCCESS',
  LOGIN_FAILURE: 'LOGIN_FAILURE',
  REGISTER_START: 'REGISTER_START',
  REGISTER_SUCCESS: 'REGISTER_SUCCESS',
  REGISTER_FAILURE: 'REGISTER_FAILURE',
  LOGOUT: 'LOGOUT',
  SET_USER: 'SET_USER',
  SET_LOADING: 'SET_LOADING',
  CLEAR_ERROR: 'CLEAR_ERROR',
};

// Reducer
const authReducer = (state, action) => {
  switch (action.type) {
    case AUTH_ACTIONS.LOGIN_START:
    case AUTH_ACTIONS.REGISTER_START:
      return {
        ...state,
        isLoading: true,
        error: null,
      };
    case AUTH_ACTIONS.LOGIN_SUCCESS:
    case AUTH_ACTIONS.REGISTER_SUCCESS:
      return {
        ...state,
        user: action.payload.user,
        token: action.payload.token,
        isAuthenticated: true,
        isLoading: false,
        error: null,
      };
    case AUTH_ACTIONS.LOGIN_FAILURE:
    case AUTH_ACTIONS.REGISTER_FAILURE:
      return {
        ...state,
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
        error: action.payload,
      };
    case AUTH_ACTIONS.LOGOUT:
      return {
        ...state,
        user: null,
        token: null,
        isAuthenticated: false,
        isLoading: false,
        error: null,
      };
    case AUTH_ACTIONS.SET_USER:
      return {
        ...state,
        user: action.payload,
        isAuthenticated: !!action.payload,
        isLoading: false,
      };
    case AUTH_ACTIONS.SET_LOADING:
      return {
        ...state,
        isLoading: action.payload,
      };
    case AUTH_ACTIONS.CLEAR_ERROR:
      return {
        ...state,
        error: null,
      };
    default:
      return state;
  }
};

// Contexto
const AuthContext = createContext(null);

// Provider do contexto
export const AuthProvider = ({ children }) => {
  const [state, dispatch] = useReducer(authReducer, initialState);
  const [isInitialized, setIsInitialized] = useState(false);

  // Verificar token no localStorage ao inicializar
  useEffect(() => {
    const initializeAuth = async () => {
      try {
        const token = localStorage.getItem('access_token');
        const userData = localStorage.getItem('user');

        // Verificar se os dados existem e são válidos
        if (token && userData && userData !== 'undefined' && userData !== 'null') {
          try {
            const user = JSON.parse(userData);
            
            // Verificar se o token ainda é válido
            try {
              const response = await authService.getCurrentUser();
              if (response) {
                dispatch({
                  type: AUTH_ACTIONS.LOGIN_SUCCESS,
                  payload: { user: response, token }
                });
              } else {
                // Token inválido, limpar localStorage
                localStorage.removeItem('access_token');
                localStorage.removeItem('user');
                dispatch({ type: AUTH_ACTIONS.LOGOUT });
              }
            } catch (error) {
              // Token inválido, limpar localStorage
              localStorage.removeItem('access_token');
              localStorage.removeItem('user');
              dispatch({ type: AUTH_ACTIONS.LOGOUT });
            }
          } catch (parseError) {
            // JSON inválido, limpar localStorage
            console.warn('Dados de usuário inválidos no localStorage, limpando...');
            localStorage.removeItem('access_token');
            localStorage.removeItem('user');
            dispatch({ type: AUTH_ACTIONS.LOGOUT });
          }
        } else {
          // Limpar dados inválidos se existirem
          if (userData === 'undefined' || userData === 'null') {
            localStorage.removeItem('access_token');
            localStorage.removeItem('user');
          }
          dispatch({ type: AUTH_ACTIONS.LOGOUT });
        }
      } catch (error) {
        console.error('Erro ao inicializar autenticação:', error);
        // Limpar localStorage em caso de erro
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        dispatch({ type: AUTH_ACTIONS.LOGOUT });
      } finally {
        setIsInitialized(true);
      }
    };

    initializeAuth();
  }, []);

  // Função de login
  const login = async (credentials) => {
    console.log('🔐 Iniciando login...', credentials);
    dispatch({ type: AUTH_ACTIONS.LOGIN_START });

    try {
      const response = await authService.login(credentials);
      console.log('✅ Login bem-sucedido:', response);
      
      // Salvar token e dados do usuário no localStorage
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));
      console.log('💾 Dados salvos no localStorage');

      dispatch({
        type: AUTH_ACTIONS.LOGIN_SUCCESS,
        payload: {
          user: response.user,
          token: response.access_token,
        },
      });
      console.log('🔄 Estado atualizado no AuthContext');

      return response;
    } catch (error) {
      console.error('❌ Erro no login:', error);
      const errorMessage = error.response?.data?.detail || 'Erro ao fazer login';
      dispatch({
        type: AUTH_ACTIONS.LOGIN_FAILURE,
        payload: errorMessage,
      });
      throw error;
    }
  };

  // Função de registro
  const register = async (userData) => {
    dispatch({ type: AUTH_ACTIONS.REGISTER_START });

    try {
      const response = await authService.register(userData);
      
      // Salvar token e dados do usuário no localStorage
      localStorage.setItem('access_token', response.access_token);
      localStorage.setItem('user', JSON.stringify(response.user));

      dispatch({
        type: AUTH_ACTIONS.REGISTER_SUCCESS,
        payload: {
          user: response.user,
          token: response.access_token,
        },
      });

      return response;
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Erro ao criar conta';
      dispatch({
        type: AUTH_ACTIONS.REGISTER_FAILURE,
        payload: errorMessage,
      });
      throw error;
    }
  };

  // Função de logout
  const logout = async () => {
    try {
      await authService.logout();
    } catch (error) {
      console.error('Erro ao fazer logout:', error);
    } finally {
      // Limpar localStorage independente do resultado da API
      localStorage.removeItem('access_token');
      localStorage.removeItem('user');
      dispatch({ type: AUTH_ACTIONS.LOGOUT });
    }
  };

  // Função para limpar erros
  const clearError = () => {
    dispatch({ type: AUTH_ACTIONS.CLEAR_ERROR });
  };

  // Função para atualizar dados do usuário
  const updateUser = (userData) => {
    const updatedUser = { ...state.user, ...userData };
    localStorage.setItem('user', JSON.stringify(updatedUser));
    dispatch({
      type: AUTH_ACTIONS.SET_USER,
      payload: updatedUser,
    });
  };

  // Função para verificar se o usuário é superusuário
  const isSuperUser = () => {
    return state.user?.is_superuser || false;
  };

  // Função para verificar se o usuário está ativo
  const isActive = () => {
    return state.user?.is_active || false;
  };

  // Valores do contexto
  const value = {
    // Estado
    user: state.user,
    token: state.token,
    isAuthenticated: state.isAuthenticated,
    isLoading: state.isLoading,
    error: state.error,
    isInitialized,

    // Funções
    login,
    register,
    logout,
    clearError,
    updateUser,
    isSuperUser,
    isActive,
  };

  // Não renderizar até que a inicialização esteja completa
  if (!isInitialized) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

// Hook para usar o contexto
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth deve ser usado dentro de um AuthProvider');
  }
  return context;
};

// Hook para verificar autenticação
export const useRequireAuth = () => {
  const { isAuthenticated, isLoading } = useAuth();
  
  if (isLoading) {
    return { isLoading: true };
  }
  
  if (!isAuthenticated) {
    return { isLoading: false, isAuthenticated: false };
  }
  
  return { isLoading: false, isAuthenticated: true };
};

export default AuthContext;
