import Button from './Button';

export default {
  title: 'hui/Button',
  component: Button,
  tags: ['autodocs'],
  parameters: { layout: 'centered' },
};

export const Primary = {
  args: {
    children: 'Click me',
    onClick: () => console.log('Button clicked'),
  },
};

export const Disabled = {
  args: {
    children: 'Disabled',
    disabled: true,
  },
};