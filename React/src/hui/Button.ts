import React from 'react';

export interface ButtonProps {
  children: React.ReactNode;
  onClick?: React.MouseEventHandler<HTMLButtonElement>;
  type?: 'button' | 'submit' | 'reset';
  disabled?: boolean;
  className?: string;
  style?: React.CSSProperties;
}

const Button: React.FC<ButtonProps> = ({
  children,
  onClick,
  type = 'button',
  disabled = false,
  className,
  style,
}) => {
  return React.createElement(
    'button',
    {
      type,
      onClick,
      disabled,
      className,
      style,
    },
    children,
  );
};

export default Button;
