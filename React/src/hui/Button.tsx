import React from 'react';

/**
 * Props for the default Button component.
 *
 * - `children`: Button content.
 * - `onClick`: Click handler.
 * - `type`: Button type (button, submit, reset).
 * - `disabled`: Whether the button is disabled.
 * - `className`: Optional CSS class.
 * - `style`: Inline styles.
 */
export interface ButtonProps {
  children: React.ReactNode;
  onClick?: React.MouseEventHandler<HTMLButtonElement>;
  type?: 'button' | 'submit' | 'reset';
  disabled?: boolean;
  className?: string;
  style?: React.CSSProperties;
}

/**
 * A lightweight, reusable button component.
 * It forwards all props to the native `<button>` element and applies the
 * supplied children as its content.
 */
export const Button: React.FC<ButtonProps> = ({
  children,
  onClick,
  type = 'button',
  disabled = false,
  className,
  style,
}) => {
  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={className}
      style={style}
    >
      {children}
    </button>
  );
};

// Default export for convenience when importing directly.
export default Button;
