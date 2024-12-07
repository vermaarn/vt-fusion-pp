import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./task.css";
import { IVisualizationTask } from "../hooks/useFetchTasks";
import FullscreenImage from "../components/FullscreenImage";
import "./keyframes.css";
import ConfettiButton from "../components/ConfettiButton";
import Candle1 from "../components/Candle1";

const QUESTION_LENGTH = 5;
const TIME_LIMIT = 90 * 1000;

function shuffle(array: any[]) {
  for (let i = array.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [array[i], array[j]] = [array[j], array[i]]; // Swap elements
  }
  return array; // Return the shuffled array
}


const tasks: IVisualizationTask[] = [
    {
      question:
        "Which of the following units of measurement can be used to determine how many chairs can fit around a rectangular table?",
      units: "",
      instructions: "",
      task_id: "0",
      set_id: "practice",
      image_link: "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/practice0.png",
      text_input_type: "multiple_choice_question",
      mc1: "Centimeters",
      mc2: "Kilograms",
      mc3: "Liters",
      mc4: "Seconds",
      test_type: "practice",
      correct_answer: "Centimeters",
      order_id: "-1",
    },
    {
      question:
        "Aubery made a tower with 5 layers of cubes, as shown. She then removed the top 2 layers of the tower. How many cubes did she remove?",
      units: "",
      instructions: "",
      task_id: "1",
      set_id: "practice",
      image_link: "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/practice1.png",
      text_input_type: "multiple_choice_question",
      mc1: "2 cubes",
      mc2: "8 cubes",
      mc3: "12 cubes",
      mc4: "24 cubes",
      test_type: "practice",
      correct_answer: "24 cubes",
      order_id: "-1",
    },
    {
      question: "What number is represented by point X on the number line?",
      units: "",
      instructions: "",
      task_id: "2",
      set_id: "practice",
      image_link: "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/practice2.png",
      text_input_type: "multiple_choice_question",
      mc1: "73",
      mc2: "82",
      mc3: "77",
      mc4: "75",
      test_type: "practice",
      correct_answer: "75",
      order_id: "-1",
    },
    {
      question:
        "The first six number of the patterns are shown. The pattern continues by adding the same number each time. What is the next number in the pattern?",
      units: "",
      instructions: "",
      task_id: "3",
      set_id: "practice",
      image_link: "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/practice3.png",
      text_input_type: "multiple_choice_question",
      mc1: "24",
      mc2: "23",
      mc3: "26",
      mc4: "21",
      test_type: "practice",
      correct_answer: "23",
      order_id: "-1",
    },
    {
      question: "Determine whether the statement is True or False.",
      units: "",
      instructions: "",
      task_id: "4",
      set_id: "practice",
      image_link: "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/practice4.png",
      text_input_type: "multiple_choice_question",
      mc1: "True",
      mc2: "False",
      test_type: "practice",
      correct_answer: "True",
      order_id: "-1",
    },
];

const PracticeTask: React.FC<{
  addResponse: (object: Object) => void;
  getResponse: () => Object;
  nextUrl: string
}> = ({ addResponse, getResponse, nextUrl }) => {
  const [currentProgress, setCurrentProgress] = useState(
    (1 * 100) / QUESTION_LENGTH
  );
  const [timerActive, setTimerActive] = useState(false);
  const [timeElapsed, setTimeElapsed] = useState(0);
  const [currentTaskIndex, setCurrentTaskIndex] = useState(0);
  const [visualizationTask, setVisualizationTask] =
    useState<IVisualizationTask>();
  const navigate = useNavigate();
  const [answer, setAnswer] = useState<number | string | null>(null);
  const [timeState, setTimeState] = useState<{
    timestamp_start: number;
    local_time_start: string;
  }>();
  const [mcArray, setMCArray] = useState(
    Array.from({ length: 10 }, (_, i) => `mc${i + 1}`)
  );
  const [showModal, setShowModal] = useState(false);
  const [blockTest, setBlockTest] = useState("");
  const [showBlockDivider, setShowBlockDivide] = useState(false);

  const handleOpenModal = () => {
    setShowModal(true);
  };

  const handleCloseModal = () => {
    setShowModal(false);
  };

  const startTimer = () => {
    setTimerActive(true);
  };

  const stopTimer = () => {
    setTimerActive(false);
    setTimeElapsed(0);
  };

  useEffect(() => {
    const timeState = {
      timestamp_start: new Date().getTime(),
      local_time_start: new Date().toLocaleTimeString("en-US"),
    };
    setTimeState(timeState);
    startTimer();
  }, [currentTaskIndex]);

  useEffect(() => {
    console.log(visualizationTask, tasks, tasks[0], "TASKS");
    if (tasks.length > 0) {
      setVisualizationTask(tasks[0]);
    }
  }, [tasks]);

  useEffect(() => {
    let interval = 0;

    if (timerActive && !showBlockDivider) {
      const startTime = Date.now() - timeElapsed;
      interval = setInterval(() => {
        const time = Date.now() - startTime;
        setTimeElapsed(time);
      }, 1000);
    }

    return () => clearInterval(interval);
  }, [timerActive, timeElapsed, showBlockDivider]);

  useEffect(() => {
    if (timeElapsed > TIME_LIMIT) {
      alert("Time is up. Let's move on to the next question!");
      setAnswer("<TIMEOUT>");
      onSubmitClick();
    }
  }, [timeElapsed]);

  const onSubmitClick = async () => {
    handleOpenModal();
    if (answer === null && timeElapsed < TIME_LIMIT) {
      alert("Please pick an answer before submitting.");
      return;
    }

    stopTimer();

    const uploadTaskAudio = async () => {
      if (!timeState) {
        return;
      }
      console.log("uploading");
      const order_id = `practice${currentTaskIndex + 1}`;

      const timestamp_end = new Date().getTime();
      addResponse({
        [order_id]: {
          ...visualizationTask,
          order_id,
          answer,
          time_elapsed: timestamp_end - timeState.timestamp_start,
          ...timeState,
          local_time_end: new Date().toLocaleTimeString("en-US"),
          timestamp_end: new Date().getTime(),
        },
      });

      setAnswer(null);

      if (currentTaskIndex < QUESTION_LENGTH - 1) {
        setCurrentTaskIndex(currentTaskIndex + 1);
        setCurrentProgress(currentProgress + (1 * 100) / QUESTION_LENGTH);
      } else if (currentTaskIndex == QUESTION_LENGTH - 1) {
        navigate(nextUrl);
      }
    };
    uploadTaskAudio();

    window.scrollTo(0, 0);
  };

  useEffect(() => {
    if (!visualizationTask?.test_type) {
      return;
    }
    if (visualizationTask.test_type !== blockTest) {
      setBlockTest(visualizationTask.test_type);
      setShowBlockDivide(true);
    }
  }, [visualizationTask]);

  useEffect(() => {
    setVisualizationTask(tasks[currentTaskIndex]);
  }, [currentTaskIndex]);

  useEffect(() => {
    const arr: any = shuffle(Array.from({ length: 10 }, (_, i) => `mc${i + 1}`))
      .map((mc_str) => {
        if (!visualizationTask) {
          return;
        }
        const mc_num = mc_str as "mc1" | "mc2" | "mc3" | "mc4";
        const option = visualizationTask[mc_num];
        if (option === "NaN" || option === "Skip" || option === undefined) {
          return "";
        }
        return option;
      })
      .filter((r) => r !== "");

    setMCArray(arr);
  }, [visualizationTask]);

  if (!visualizationTask) {
    return <div>Loading...</div>;
  }

  if (showBlockDivider) {
    const onClickBlockContinue: React.MouseEventHandler<HTMLButtonElement> = (
      e
    ) => {
      e.preventDefault();
      setShowBlockDivide(false);
    };

    const responses: any = getResponse();
    const mc: IVisualizationTask = responses[`practice${currentTaskIndex}`];
    const block_items: boolean[] = Object.keys(responses)

      .map((k) => {
        if (responses[k]?.test_type === mc.test_type) {
          return responses[k].correct_answer === responses[k].answer;
        } else {
          return false;
        }
      })
      .filter((i) => i !== false);

    const num_test_items = tasks.length
    const num_correct_items = 0
    return (<div
        id="task-container"
        className="px-20 py-10 flex flex-col h-screen w-full"
      >
        <div className="h-full flex my-6">
          <div className="w-1/4 justify-center my-auto ml-16">
            <img src={`/images/section-divider-1.svg`} className="" />
          </div>
          <div className="justify-center my-auto">
            <div className="mx-auto text-4xl text-center space-y-12">
              <div>
              Great! You've just finished the warm up round!
              </div>
              <div>
                In the previous part you answered{" "}
                <span className="text-green-500">{num_correct_items}</span> out
                of <span className="text-green-500">{num_test_items}</span>{" "}
                correctly!
              </div>
              <div>
                Let's get started with the real trial!
              </div>
            </div>
          </div>
        </div>
        <button
          onClick={onClickBlockContinue}
          className="w-full h-16 mb-16 btn bg-[#fa8072] text-white font-bold uppercase tracking-wide rounded-md py-3 px-6 transition-all ease-in-out duration-200 shadow-md hover:bg-[#f97263] hover:translate-y-[-2px] active:translate-y-[2px] active:shadow-inner focus:outline-none focus-visible:ring-2 focus-visible:ring-[#f97263] focus-visible:ring-offset-2"
        >
          Let's keep going
        </button>
      </div>
      )
  }

  if (showBlockDivider) {
    const onClickBlockContinue: React.MouseEventHandler<HTMLButtonElement> = (
      e
    ) => {
      e.preventDefault();
      setShowBlockDivide(false);
    };

      return (
        <div
        id="task-container"
        className="px-20 py-10 flex flex-col h-screen w-full"
      >
        <div className="h-full flex my-6">
          <div className="w-1/4 justify-center my-auto ml-16">
            <img src={`/images/section-divider-1.svg`} className="" />
          </div>
          <div className="justify-center my-auto">
            <div className="mx-auto text-4xl text-center space-y-12">
              <div>
                Let's warm up! You can continue after you answer all of the questions correctly.
              </div>
             
            </div>
          </div>
        </div>
        <button
          onClick={onClickBlockContinue}
          className="w-full h-16 mb-16 btn bg-[#fa8072] text-white font-bold uppercase tracking-wide rounded-md py-3 px-6 transition-all ease-in-out duration-200 shadow-md hover:bg-[#f97263] hover:translate-y-[-2px] active:translate-y-[2px] active:shadow-inner focus:outline-none focus-visible:ring-2 focus-visible:ring-[#f97263] focus-visible:ring-offset-2"
        >
          Let's keep going
        </button>
      </div>
      );
  }

  return (
    <div
      key={currentTaskIndex}
      id="overall"
      className="px-20 py-10 flex flex-col space-y-2"
    >
      <h1 className="text-4xl font-bold">What does this graph say?</h1>
      <p className="mt-4">
        Take a look at the graph below and try to answer the question as quickly
        and as accurately as you can.
      </p>
      <div className="mt-6">
        You can take up to {Math.floor(TIME_LIMIT / 1000)} seconds to submit
        your response!{""} Here's how long it's been so far:{" "}
        <span className="text-blue-400">
          {Math.floor(timeElapsed / 1000)} seconds{""}.
        </span>
      </div>

      <div className="mt-8 pt-2">
        <div>
          Current progress: {currentTaskIndex + 1} / {tasks.length}{" "}
        </div>
        <div className="bg-gray-300 rounded-lg">
          <div
            className="bg-green-300 h-4 rounded-lg"
            style={{
              width: `${Math.round(currentProgress)}%`,
              backgroundColor: "green",
            }}
          ></div>
        </div>
        <br />
      </div>
      <div
        style={{ width: "1200px" }}
        className="flex flex-col border mx-auto p-6 bg-white rounded-lg shadow-lg mt-6"
      >
        <div>
          <FullscreenImage
            key={visualizationTask.image_link}
            src={visualizationTask.image_link}
            alt={visualizationTask.image_link}
          />
        </div>
        <div className="font-bold">Question: </div>
        <div>{visualizationTask.question}</div>
        <div className="font-bold">Answer: </div>
        <div className="mb-4">Please select one of the choices below.</div>
        <div className="flex flex-col justify-center items-center w-3/4 mx-auto">
          {visualizationTask.text_input_type === "multiple_choice_question" &&
            mcArray.map((option, idx) => {
              const option_labels = Array.from("ABCDEFGHIJ");
              if (option && option !== "NaN" && option != "Skip") {
                return (
                  <div
                    key={option}
                    onClick={() => setAnswer(option)}
                    className={`
                      ${
                        answer === option
                          ? "bg-[#ddf4ff] border-blue-400"
                          : "border-gray-300 hover:bg-[#ddf4ff] hover:border-[#1cb0f6]"
                      }
                      cursor-pointer p-4 h-16 flex items-center min-w-full rounded-lg border-2 border-b-[6px] mb-2 transition-all duration-100  active:border-b-2`}
                  >
                    <p className="flex justify-center items-center w-12 h-12 rounded-lg text-center mr-4">
                      {option_labels[idx]}.
                    </p>
                    <p className="w-full text-center text-gray-700">{option}</p>
                  </div>
                );
              } else {
                return <></>;
              }
            })}
        </div>
        {/* <Candle1 /> */}
        <ConfettiButton onClickAction={onSubmitClick} />
      </div>
    </div>
  );
};

export default PracticeTask;
