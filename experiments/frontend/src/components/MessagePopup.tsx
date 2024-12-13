import React, { useEffect, useState } from "react";
import "./responseModal.css";

const fadeInOpacityKeyframes = `
  @keyframes fadeInOpacity {
    0% {
      opacity: 0;
    }
    10% {
      opacity: 1;
    }
    70% {
      opacity: 1;
    }
    100% {
      opacity: 0;
    }
  }
`;

const MessagePopup: React.FC<{
  message: string;
}> = ({ message }) => {
  // const styles = {
  //   modal: {
  //     animationName: "fadeInOpacity",
  //     animationIterationCount: "1",
  //     animationTimingFunction: "ease-out",
  //     animationDuration: `${timeout}ms`,
  //     animationFillMode: "forwards",
  //   },
  // };

  const [openMessageModal, setOpenMessageModal] = useState(false);

  useEffect(() => {
    if (openMessageModal) {
      const timer = setTimeout(() => {
        setOpenMessageModal(false);
      }, timeout);
      return () => clearTimeout(timer);
    }
  }, [openMessageModal, timeout]);

  if (!openMessageModal) {
    return <></>
  }

  return (
    <>
      <style>{fadeInOpacityKeyframes}</style>
        <div
          className="fixed inset-0 bg-black bg-opacity-80 flex items-center justify-center z-50"
        >
          <div className="h-24 w-1/2 mx-auto rounded-lg bg-white text-4xl flex items-center justify-center">
            {message}
          </div>
        </div>

    </>
  );
};

export default MessagePopup;
