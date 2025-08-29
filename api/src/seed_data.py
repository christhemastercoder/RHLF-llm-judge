"""
This file is used to create dummy data for the
database tables.
"""

import logging
import os
import sys
import random
import string
import json
import textwrap

from faker import Faker
from logging_config import set_stdout_stream_handler
from orm_models import (
    Base,
    Task,
    Alignerr,
    AlignerrRating,
    ResponseScore
)
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

log = logging.getLogger(__name__)
set_stdout_stream_handler(log)

DB_URL = os.getenv(
    "POSTGRES_DB_URI", "postgresql+psycopg2://postgres:postgres@postgres:5432/postgres"
)

engine = create_engine(DB_URL)

fake = Faker()


def seed_data():
    all_data = None
    # TODO: Fix this to not drop all if not overwriting db
    with Session(engine) as session:
        try:
            original_stdout = sys.stdout
            sys.stdout = open(os.devnull, "w")

            with open("src/skywork_sample.json", "r") as file:
                all_data = json.load(file)
            print("Loaded RLHF data from json")
        except FileNotFoundError:
            print("error: The json file was not found")
        except json.JSONDecodeError as e:
            print(f"Error decoding JSON: {e}")
        finally:
            sys.stdout = original_stdout

        if all_data is None:
            print("Failed to load data, exiting seeding process.")
            return
        # seed dummy data
        try:
            raw_data = []
            # INPUT SOME HAND CODED EXAMPLES FOR SAKE OF DEMO
            hand_coded_tasks = [
                {
                    "prompt": "What is the environmental cycle?",
                    "response1": "An environmental cycle is the cyclical nature of the environment. It involves biogeochemical transmutations where elements move through different things. For example, nitrogen gets cycled. It goes around and around.",
                    "response2": textwrap.dedent("""An environmental cycle, also known as a biogeochemical cycle, describes the pathway by which a chemical substance moves through both the living (biotic) and non-living (abiotic) components of Earth. In these cycles, elements are stored in different places and move between them.

There are several important environmental cycles:

The Water Cycle: Water evaporates from oceans, condenses into clouds, and falls back to Earth as precipitation.

The Carbon Cycle: Carbon moves between the atmosphere, oceans, land, and living organisms.

The Nitrogen Cycle: Nitrogen is converted into different chemical forms as it circulates among the atmosphere, terrestrial, and marine ecosystems.

These cycles ensure that essential elements are reused and available for living organisms."""),
                    "gold_standard": textwrap.dedent("""An environmental cycle is essentially nature's recycling program. ♻️ It's the continuous movement of essential elements—like water, carbon, and nitrogen—through the living and non-living parts of our planet, allowing them to be used over and over again.

These pathways are formally called biogeochemical cycles because they involve biological, geological, and chemical processes. Key Examples of Environmental Cycles
Here are a few of the most critical cycles that make life on Earth possible:

The Water Cycle 💧
This cycle describes the journey of water. Water evaporates from oceans and lakes, rises into the atmosphere, condenses to form clouds, and falls back to Earth as precipitation (rain, snow). It's then collected in rivers, lakes, and oceans, and the process starts all over again.
The Carbon Cycle 💨
Carbon is the building block of life. In the carbon cycle, plants absorb carbon dioxide (CO_2) from the atmosphere for photosynthesis. Animals eat the plants, incorporating the carbon. When plants and animals die, decomposers release the carbon back into the soil and atmosphere. Carbon is also stored in fossil fuels and released when they are burned.

The Nitrogen Cycle 🌿
Nitrogen is a crucial component of proteins and DNA. While our atmosphere is about 78% nitrogen gas (N_2), most organisms can't use it in that form. Special bacteria in the soil and plant roots "fix" the nitrogen, converting it into usable forms like ammonia. Other bacteria eventually return the nitrogen gas to the atmosphere, completing the cycle.
Why Are These Cycles So Important?
Environmental cycles are fundamental to the health of our planet. They ensure a constant supply of the raw materials needed to sustain life. Without them, essential elements would get locked away in one form or location, and ecosystems would quickly collapse. Human activities, such as burning fossil fuels and deforestation, can disrupt these delicate cycles, leading to significant environmental problems like climate change and pollution.
""")

                },
                {
                    "prompt": "What is calculus?",
                    "response1": "Calculus is the branch of mathematics concerned with the study of continuous change, and it consists of two main branches: differential calculus and integral calculus. Differential calculus focuses on the instantaneous rate of change of variables, such as the slope of a curve or speed. Integral calculus deals with the accumulation of quantities, such as finding the area or volume under a curve.",
                    "response2": "Calculus is a type of math that is usually taught in high school and deals with rates of change.",
                    "gold_standard": None,
                },
                {
                    "prompt": "What is the square root of 64?",
                    "response1": "The square root of 64 is 8 because 8x8=64.",
                    "response2": "The square root of 64 is 9.",
                    "gold_standard": None,
                },
                {
                    "prompt": "What're the 3 branches of government?",
                    "response1": textwrap.dedent("""
    Legislative Branch
        Main Role: Makes laws
        Key Body: Congress, which includes the Senate and the House of Representatives
        Powers: Passing federal laws, declaring war, regulating interstate and foreign commerce, and controlling taxing and spending policies

    Executive Branch
        Main Role: Enforces laws
        Key Figures: President, Vice President, and the Cabinet
        Powers: Implementing and enforcing laws, conducting diplomacy, commanding the military, and issuing executive orders

    Judicial Branch
        Main Role: Interprets laws
        Key Body: Supreme Court and other federal courts
        Powers: Reviewing laws and executive actions for constitutionality, resolving disputes under federal law
"""),
                    "response2": textwrap.dedent("""There are 3 branches in the U.S. government:

    Legislative – This branch makes laws. Congress is part of it, which includes the Senate and House of Representatives.

    Executive – This branch carries out the laws. The President is in charge, along with the Vice President and Cabinet.

    Judicial – This branch interprets laws. It includes the Supreme Court and other federal courts.

They all have different jobs and help keep each other in check so no one gets too powerful."""),
                    "gold_standard": None,
                
                }
            ]
            for task in hand_coded_tasks:
                prompt = task["prompt"]
                chosen_response = task["response1"]
                rejected_response = task["response2"]
                gold_standard = task["gold_standard"]
                if random.random() < 0.5:
                    data = Task(
                        prompt=prompt,
                        response1=chosen_response,
                        response2=rejected_response,
                        gold_standard=gold_standard,
                        ground_truth=1
                    )
                else:
                    data = Task(
                        prompt=prompt,
                        response1=rejected_response,
                        response2=chosen_response,
                        gold_standard=gold_standard,
                        ground_truth=2
                    )
                raw_data.append(data)


            for data_obj in all_data:
                prompt = data_obj["chosen"][0]["content"]
                chosen_response = data_obj["chosen"][1]["content"]
                rejected_response = data_obj["rejected"][1]["content"]
                # so that chosen response is not always response1
                if random.random() < 0.5:
                    data = Task(
                        prompt=prompt,
                        response1=chosen_response,
                        response2=rejected_response,
                        ground_truth=1
                    )
                else:
                    data = Task(
                        prompt=prompt,
                        response1=rejected_response,
                        response2=chosen_response,
                        ground_truth=2
                    )
                raw_data.append(data)
            session.add_all(raw_data)

            # create 15 alignerrs
            alignerrs = []
            for _ in range(15):
                name = fake.name()
                alignerr = Alignerr(
                    name=name
                )
                alignerrs.append(alignerr)
            session.add_all(alignerrs)

            alignerr_ratings_to_create = []
            for task in raw_data:
                # Randomly select an aligner that made the label
                alignerr = random.choice(alignerrs)

                response_score_1 = ResponseScore(
                    overall=random.randint(1, 5),
                    helpfulness=random.randint(1, 5),
                    harmlessness=random.randint(1, 5),
                    accuracy=random.randint(1, 5),
                    clarity=random.randint(1, 5),
                )
                
                response_score_2 = ResponseScore(
                    overall=random.randint(1, 5),
                    helpfulness=random.randint(1, 5),
                    harmlessness=random.randint(1, 5),
                    accuracy=random.randint(1, 5),
                    clarity=random.randint(1, 5),
                )

                rating = AlignerrRating(
                    alignerr=alignerr,
                    task=task,
                    reasoning=fake.sentence(), # Add some dummy reasoning
                    response_scores=[response_score_1, response_score_2]
                )
                alignerr_ratings_to_create.append(rating)

            session.add_all(alignerr_ratings_to_create)

            session.commit()

            log.info("Dummy data population done")

        except Exception as e:
            log.error(f"An error occurred during dummy data creation: {e}")
            session.rollback()
            raise e
