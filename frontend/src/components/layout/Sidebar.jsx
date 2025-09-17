import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import {
  HomeIcon,
  TagIcon,
  CubeIcon,
  ShoppingBagIcon,
  UsersIcon,
  CreditCardIcon
} from '@heroicons/react/24/outline';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
  { name: 'Categorias', href: '/categorias', icon: TagIcon },
  { name: 'Produtos', href: '/produtos', icon: CubeIcon },
  { name: 'Pedidos', href: '/pedidos', icon: ShoppingBagIcon },
  { name: 'Clientes', href: '/clientes', icon: UsersIcon },
];

const Sidebar = ({ isOpen, onClose }) => {
  const location = useLocation();

  return (
    <>
      {/* Overlay para mobile */}
      {isOpen && (
        <div 
          className="fixed inset-0 bg-black bg-opacity-50 z-40 lg:hidden"
          onClick={onClose}
        />
      )}

      {/* Sidebar */}
      <div className={`fixed inset-y-0 left-0 z-50 w-64 bg-white shadow-lg transform transition-transform duration-300 ease-in-out lg:translate-x-0 lg:static lg:inset-0 lg:z-auto lg:shadow-lg lg:w-64 ${
        isOpen ? "translate-x-0" : "-translate-x-full"
      }`}>
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="flex items-center justify-center h-16 px-4 bg-primary-600">
            <h1 className="text-xl font-bold text-white">BizManager</h1>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-2">
            {navigation.map((item) => {
              const isActive = location.pathname === item.href;
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  onClick={onClose}
                  className={`flex items-center px-3 py-2 text-sm font-medium rounded-lg transition-colors duration-200 ${
                    isActive
                      ? "bg-primary-100 text-primary-700 border-r-2 border-primary-600"
                      : "text-gray-700 hover:bg-gray-100 hover:text-gray-900"
                  }`}
                >
                  <item.icon className="w-5 h-5 mr-3" />
                  {item.name}
                </Link>
              );
            })}
          </nav>

          {/* Assinatura */}
          <div className="p-4 border-t border-gray-200">
            <Link
              to="/assinatura"
              className="flex items-center px-3 py-2 text-sm font-medium text-gray-700 rounded-lg hover:bg-gray-100 hover:text-gray-900 transition-colors duration-200"
            >
              <CreditCardIcon className="w-5 h-5 mr-3" />
              Assinatura
            </Link>
          </div>
        </div>
      </div>
    </>
  );
};

export default Sidebar;
