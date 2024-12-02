import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./task.css";
import { IVisualizationTask } from "../hooks/useFetchTasks";
import FullscreenImage from "../components/FullscreenImage";

const visualizationTask: IVisualizationTask = {
  image_link:
    "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/practice/penguin_pie_chart.svg",
  question:
    "How many times larger is the population of Adelie penguins compared to that of Chinstrap penguins?",
  units: "times",
  instructions:
    "This is a practice round for you to try out before starting the study. Because graphs can be complicated to look at, you'll be shown a description about the graph above the image. There will be a question just below the image.",
  task_id: "practice",
  set_id: "practice",
  text_input_type: "multiple_choice_question",
};

const TIME_LIMIT = 90 * 1000

const PracticeTask: React.FC<{
  nextUrl: string;
  addResponse: (object: Object) => void;
}> = ({ nextUrl, addResponse }) => {
  const mcArray: string[] = ['2', '2.22', '3', '3.22'];
  const navigate = useNavigate();
  const [timeElapsed, setTimeElapsed] = useState(0);
  const [timerActive, setTimerActive] = useState(false);
  const [answer, setAnswer] = useState<string | null>(null);
  const [timeState, setTimeState] = useState<{
    timestamp_start: number;
    local_time_start: string;
    time_limit: number;
  }>();

  useEffect(() => {
    const timeState = {
      timestamp_start: new Date().getTime(),
      local_time_start: new Date().toLocaleTimeString("en-US"),
      time_limit: 20000,
    };
    setTimeState(timeState);
  }, []);

  useEffect(() => {
    let interval: any = 0;

    if (timerActive) {
      const startTime = Date.now() - timeElapsed;
      interval = setInterval(() => {
        const time = Date.now() - startTime;
        setTimeElapsed(time);
      }, 1000);
    }

    return () => clearInterval(interval);
  }, [timerActive, timeElapsed]);

  const startTimer = () => {
    setTimerActive(true);
  };

  const stopTimer = () => {
    setTimerActive(false);
  };

  useEffect(() => {
    console.log("Starting record");
    startTimer();
  }, []);

  useEffect(() => {
    if (timeElapsed > TIME_LIMIT) {
      alert("Time is up. Let's move on to the next question!");
      setAnswer("<TIMEOUT>");
      onSubmitClick();
    }
  }, [timeElapsed]);

  const uploadTaskAudio = async () => {
    const task_id = visualizationTask?.task_id;

    if (!task_id || !timeState) {
      return;
    }
    const order_id = `order0`;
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
    navigate(nextUrl);
  };

  const onSubmitClick = async () => {
    if (answer === null) {
      alert("Please input a number before submitting.");
      return;
    }
    stopTimer();
    uploadTaskAudio();
    window.scrollTo(0, 0);
  };

  return (
    <div id="overall" className="px-20 py-10 flex flex-col space-y-2">
      <h1 className="text-4xl font-bold">Let's Practice: What does this graph say?</h1>
      <p className="mt-4">
        Take a look at the graph below and try to answer the question as quickly
        and as accurately as you can.
      </p>
      <div className="">
        You can take up to {Math.floor(TIME_LIMIT / 1000)} seconds to submit
        your response!{""} Here's how long it's been so far:{" "}
        <span className="text-blue-400">
          {Math.floor(timeElapsed / 1000)} seconds{""}.
        </span>
      </div>

      <div
        style={{ width: "1200px" }}
        className="flex flex-col border mx-auto p-6 bg-white rounded-lg shadow-lg mt-6"
      >
         <FullscreenImage
          key={visualizationTask.image_link}
          src={visualizationTask.image_link}
          alt={visualizationTask.image_link}
        />
        <div className="font-bold">Question: </div>
        <div>{visualizationTask.question}</div>
        <div className="font-bold">Answer: </div>
        <div className="mb-4">Please select one of the choices below.</div>
        <div className="space-y-4 mt-4 mx-auto w-full text-center">
          {visualizationTask.text_input_type === "multiple_choice_question" &&
            mcArray.map((option, idx) => {
              const option_labels = Array.from("ABCDEFGHIJ");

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
                  <b className="flex mx-4">{option_labels[idx]}. </b> {option}
                </div>
              );
            })}
        </div>

        {
          <button
            // disabled={Math.floor(timeElapsed / 1000) < 20 || answer === null}
            onClick={onSubmitClick}
            className={`${
              Math.floor(timeElapsed / 1000) < 20
                ? "bg-gray-100 hover:bg-gray-300"
                : "bg-gray-300 hover:bg-gray-400 cursor-pointer"
            } px-4 py-2 mt-4 rounded-sm`}
          >
            Submit Answer
          </button>
        }
      </div>
    </div>
  );
};

export default PracticeTask;
