import openai
from dotenv import find_dotenv, load_dotenv
import time
import logging
from datetime import datetime

load_dotenv()

client = openai.OpenAI()
model = "gpt-4"

'''
#===Create our assistant===#
personal_trainer_assis = client.beta.assistants.create(
    name="Personal Trainer",
    instructions="You are the best personal trainer and nutritionist",
    model=model
)

assistant_id = personal_trainer_assis.id
print(assistant_id)

#===Thread===#
thread=  client.beta.threads.create(
    messages=[
        {
            "role": "user",
            "content": "How do I get started working out as a beginner to build muscles?",
        }
    ]
)

thread_id = thread.id
print(thread_id)
'''

assistant_id = "asst_tkwDckw3WHBYvCwixspXBpXa"
thread_id = "thread_hEZ6zWodNzwKALAyNyftvvxr"

message = "What diet plans should I have along with doing exercises?"
message = client.beta.threads.messages.create(
    thread_id= thread_id,
    role= "user",
    content= message
)

#===Run our assitant===
run = client.beta.threads.runs.create(
    thread_id = thread_id,
    assistant_id= assistant_id,
    instructions="Please address the user as James Bond"
)

def wait_for_run_completion(client, thread_id, run_id, sleep_interval=5, timeout=120):
    """
    Waits for a run to complete and prints the elapsed time.

    :param client: The OpenAI client object.
    :param thread_id: The ID of the thread.
    :param run_id: The ID of the run.
    :param sleep_interval: Time in seconds to wait between checks.
    :param timeout: Maximum time in seconds to wait before giving up.
    """
    start_time = time.time()

    while True:
        try:
            run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run_id)
            
            if run.status == "failed":
                print(f"Error: {run.last_error}")
                
            print(f"Run status: {run.status}")  # DEBUG PRINT

            if run.status == "completed":
                elapsed_time = run.completed_at - run.created_at
                formatted_elapsed_time = time.strftime(
                    "%H:%M:%S", time.gmtime(elapsed_time)
                )
                print(f"✅ Run completed in {formatted_elapsed_time}")
                logging.info(f"Run completed in {formatted_elapsed_time}")

                # Get latest message
                messages = client.beta.threads.messages.list(thread_id=thread_id)
                last_message = messages.data[0]
                response = last_message.content[0].text.value
                print(f"🤖 Assistant Response:\n{response}")
                break

            elif run.status == "failed":
                print("❌ Run failed.")
                break
            elif run.status == "cancelled":
                print("⚠️ Run was cancelled.")
                break

            # Timeout check
            if time.time() - start_time > timeout:
                print("⏰ Run took too long. Timeout.")
                break

        except Exception as e:
            logging.error(f"An error occurred while retrieving the run: {e}")
            break

        logging.info("Waiting for run to complete...")
        time.sleep(sleep_interval)


wait_for_run_completion(client= client, thread_id=thread_id, run_id=run.id)

run_steps = client.beta.threads.runs.steps.list(thread_id = thread_id, run_id=run.id)
print(f"run_steps---> {run_steps.data[0]}")