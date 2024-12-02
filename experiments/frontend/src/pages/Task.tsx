import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./task.css";
import { IVisualizationTask } from "../hooks/useFetchTasks";
import FullscreenImage from "../components/FullscreenImage";

const QUESTION_LENGTH = 56;
const TIME_LIMIT = 90 * 1000;

function shuffle(array: any[]) {
  for (let i = array.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [array[i], array[j]] = [array[j], array[i]]; // Swap elements
  }
  return array; // Return the shuffled array
}

const Task: React.FC<{
  tasks: IVisualizationTask[];
  addResponse: (object: Object) => void;
}> = ({ tasks, addResponse }) => {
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
  const [mcArray, setMCArray] = useState(Array.from({ length: 10 }, (_, i) => `mc${i + 1}`))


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

    if (timerActive) {
      const startTime = Date.now() - timeElapsed;
      interval = setInterval(() => {
        const time = Date.now() - startTime;
        setTimeElapsed(time);
      }, 1000);
    }

    return () => clearInterval(interval);
  }, [timerActive, timeElapsed]);

  useEffect(() => {
    if (timeElapsed > TIME_LIMIT) {
      alert("Time is up. Let's move on to the next question!");
      setAnswer("<TIMEOUT>");
      onSubmitClick();
    }
  }, [timeElapsed]);

  const onSubmitClick = async () => {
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
      const order_id = `order${currentTaskIndex + 1}`;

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
        console.log("AAA");
      } else if (currentTaskIndex == QUESTION_LENGTH - 1) {
        navigate("/survey");
      }
    };
    uploadTaskAudio();

    window.scrollTo(0, 0);
  };

  useEffect(() => {
    setVisualizationTask(tasks[currentTaskIndex]);
  }, [currentTaskIndex]);

  useEffect(() => {
    const arr: any = shuffle(Array.from({ length: 10 }, (_, i) => `mc${i + 1}`)).map((mc_str) => {
      if (!visualizationTask) {
        return
      }
      const mc_num = mc_str as "mc1" | "mc2" | "mc3" | "mc4";
      const option = visualizationTask[mc_num];
      if (option === "NaN" || option === "Skip" || option === undefined) {
        return ""
      }
      return option
    }).filter((r) => r !== "")

    setMCArray(arr)
  }, [visualizationTask])

  if (!visualizationTask) {
    return <div>Loading...</div>;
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
        {/* <img
          key={visualizationTask.image_link}
          className="mx-auto"
          style={{ maxWidth: "700px", maxHeight: "500px" }}
          src={visualizationTask.image_link}
          alt={visualizationTask.image_link}
        /> */}
        <div >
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
        <div className="space-y-4 mt-4 mx-auto w-full text-center">
          {visualizationTask.text_input_type === "multiple_choice_question" &&
            mcArray.map((option, idx) => {
                const option_labels = Array.from("ABCDEFGHIJ");
                if (option && option !== "NaN" && option != "Skip") {
                  return (
                    <div
                      key={option}
                      onClick={() => setAnswer(option)}
                      className={`flex justify-left mx-auto py-2 w-1/2 text-left my-auto cursor-pointer rounded-lg align-middle ${
                        answer === option
                          ? "bg-orange-300"
                          : "bg-gray-200 hover:bg-orange-200"
                      }`}
                    >
                      <b className="flex mx-4">{option_labels[idx]}. </b>{" "}
                      {option}
                    </div>
                  );
                } else {
                  return <></>;
                }
              }
            )}
        </div>

        {
          <button
            onClick={onSubmitClick}
            className={
              "bg-gray-300 hover:bg-gray-400 cursor-pointer px-4 py-2 mt-4 rounded-sm"
            }
          >
            Submit Answer
          </button>
        }
      </div>
    </div>
  );
};

export default Task;
