import { Request, Response } from "express";
import { BadRequestError, InternalServerError } from "../../utils/Errors";
import {
  sendHttpCreated,
  sendHttpError,
  sendHttpOk,
} from "../../utils/Responses";
import { Answer, IAnswer } from "./AnswerSchema";
import { GetObjectCommand, ListObjectsCommand } from "@aws-sdk/client-s3";
import dotenv from "dotenv";
import csv from "csv-parser";
import fs from "fs";

dotenv.config();

const BASE_IMAGE_LINK =
  "https://data-visualization-benchmark.s3.us-west-2.amazonaws.com";
const AWS_BUCKET = "data-visualization-benchmark";
let condition_iteration = 0;
let conditions_completed = [];
let pending_conditions = [
  75, 82, 90, 98, 103, 106, 107, 108, 109, 112, 114, 118, 121, 133, 146, 158,
  160, 162, 167, 173, 175, 176, 177, 178, 179, 183, 187, 189, 193, 195, 196,
  197, 203, 205, 206, 207, 211, 216, 219, 223, 227, 234, 240, 241, 243, 244,
  246, 249, 252, 256, 257, 259, 260, 262, 264, 269, 274, 281, 282, 283, 289,
  294, 300, 301, 302, 305,
];
//   20, 21, 22, 36, 46, 53, 60, 65, 66, 72, 73, 74
// ];
let pending_counter = 0;

export class AnswerController {
  private num_items = 46; //230/5
  private stimuli_dir: string;

  constructor() {
    const stimli_dir = process.env.STIMULI_DIR;

    if (!stimli_dir) {
      throw new InternalServerError("Stimuli directory not found");
    }
    this.stimuli_dir = stimli_dir;
    // this.experiment_dir = `${stimli_dir}/experiment_jsons`;
  }

  readConditions() {
    return async (req: Request, res: Response) => {
      const conditions: any[] = [];
      condition_iteration = pending_conditions[pending_counter];

      // grab all rows inbetween start and end (e.g first 25 rows)
      let count = 0;
      const start = this.num_items * condition_iteration;
      const end = this.num_items * (condition_iteration + 1);
      fs.createReadStream(`${this.stimuli_dir}/experiments.csv`)
        .pipe(csv())
        .on("data", (data) => {
          if (count < end && count >= start) {
            conditions.push(data);
          }
          count++;
        })
        .on("end", () => {
          // console.log(this.conditions);
          // Handle the parsed data here
          sendHttpOk(res, { tasks: conditions });
          console.log(
            "Iteration: ",
            condition_iteration,
            "Id count: ",
            condition_iteration + 75
          );
          condition_iteration += 1;
          pending_counter += 1;
          // if (condition_iteration === 5) {
          //   condition_iteration = 0
          // }
        });

      // node read csv file
    };
  }

  list() {
    return async (req: Request, res: Response) => {};
  }

  results() {
    return async (req: Request, res: Response) => {};
  }

  createAudio() {
    return async (req: Request, res: Response) => {
      if (!req.file) {
        return res.status(400).send("No file uploaded.");
      }
      return res.send(`File uploaded successfully: ${req.file.filename}`);
    };
  }

  create() {
    return async (req: Request, res: Response) => {
      const {
        study_end_timestamp,
        study_start_timestamp,
        parsed_params,
        survey,
        ...order
      } = req.body;

      // const imageUrl = `${BASE_IMAGE_LINK}/${testType}/images/${imageFile}`;

      try {
        const newAnswer = await Answer.create({
          study_end_timestamp,
          study_start_timestamp,
          parsed_params,
          survey,
          order,
        });
        // console.log(newAnswer)

        if (newAnswer) {
          sendHttpCreated(res, "Study response profile created");
        } else {
          throw new InternalServerError("Couldn't create response profile");
        }
      } catch (err: any) {
        console.log("ERROR", err);
        sendHttpError(res, err.message);
      }
    };
  }
}
