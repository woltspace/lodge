import { motion, useReducedMotion, type HTMLMotionProps } from "motion/react";
import { phoneMotion } from "./motionStyle";

// Feedback only: the native button retains its normal click and keyboard behavior.
export function GentleButton(props: HTMLMotionProps<"button">) {
  const reduced = useReducedMotion();
  return <motion.button {...props} whileTap={reduced ? undefined : { scale: phoneMotion.pressScale }}
    transition={phoneMotion.spring} />;
}
