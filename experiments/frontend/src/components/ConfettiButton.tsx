import React from "react";
import confetti from "canvas-confetti";

const ConfettiButton: React.FC<{onClickAction: () => Promise<void>}> = ({onClickAction}) => {
  const handleButtonClick = async (e: React.MouseEvent<HTMLButtonElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const center = {
      x: rect.left + rect.width / 2,
      y: rect.top + rect.height / 2,
    };
    const origin = {
      x: center.x / window.innerWidth,
      y: center.y / window.innerHeight,
    };

    // Confetti cannon logic
    const fire = (particleRatio: number, opts: any) => {
      confetti({
        ...opts,
        particleCount: Math.floor(200 * particleRatio),
      });
    };

    const confettiExplosion = () => {
      fire(0.25, {
        spread: 26,
        startVelocity: 55,
        origin,
      });
      fire(0.2, {
        spread: 60,
        origin,
      });
      fire(0.35, {
        spread: 100,
        decay: 0.91,
        origin,
      });
      fire(0.1, {
        spread: 120,
        startVelocity: 25,
        decay: 0.92,
        origin,
      });
      fire(0.1, {
        spread: 120,
        startVelocity: 45,
        origin,
      });
    };

    confettiExplosion();
    await onClickAction()
  };

  return (

      <button
        onClick={handleButtonClick}
        className=" mt-6 btn bg-[#fa8072] text-white font-bold uppercase tracking-wide rounded-md py-3 px-6 transition-all ease-in-out duration-200 shadow-md hover:bg-[#f97263] hover:translate-y-[-2px] active:translate-y-[2px] active:shadow-inner focus:outline-none focus-visible:ring-2 focus-visible:ring-[#f97263] focus-visible:ring-offset-2"
      >
        Submit Answer
      </button>
  );
};

export default ConfettiButton;
