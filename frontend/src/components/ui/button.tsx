// shadcn/ui-style Button (class-variance-authority + tailwind-merge).
import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-full text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-wa-teal disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        default: "bg-wa-dark text-white hover:bg-wa-teal",
        accent: "bg-wa-green text-white hover:bg-emerald-500",
        outline: "border border-wa-teal text-wa-dark bg-white hover:bg-emerald-50",
        ghost: "text-white hover:bg-white/10",
        light: "bg-white text-wa-dark hover:bg-emerald-50",
      },
      size: { default: "h-11 px-5", sm: "h-9 px-3 text-xs", lg: "h-12 px-7 text-base", icon: "h-11 w-11" },
    },
    defaultVariants: { variant: "default", size: "default" },
  },
);

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement>, VariantProps<typeof buttonVariants> {}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(({ className, variant, size, ...props }, ref) => (
  <button ref={ref} className={cn(buttonVariants({ variant, size, className }))} {...props} />
));
Button.displayName = "Button";
