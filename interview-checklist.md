# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.so basically it is a chatbot which uses a handbook which has the  predifined rules and we can ask question and answers related to that only 
2.The rule ID quoted from the search , the code that removes a made-up rule ID and your evals .Module 6 uses automated evals to test 14 scenarios. We use record-and-replay for consistent testing, and GitHub Actions runs the tests on every push. We deliberately changed the meal limit from ₹2,500 to ₹100, and the eval failed, proving that regressions are detected.
3.the employee can only take its own data and cannot ask the agent for someone else's data using their ids . this may create a case of prompt injection . the AI agent is not allowed to make financial approval decisions. Gemini is only responsible for reading and extracting information from receipt images.
4.whenever the api is limited we keep on trying exponential for three tries so if the first try is at 5 sec the next try is at 10 sec and the final try comes at 15 sec and then  we report an error . or else the system would stop indefinitely until a resolution is found.
5.only data from the handbook goes to the ai model and the api keys from .env 
6.vector databse used for storing similar concept together,tims model .
7.  The tokens and seconds under a reply the cost . the cost depends on number of changes and amount of time taken for that command and number of tokens required for the reply.after 4 calls to the different tools we stop .We measure cost using token usage and LangSmith, and latency using response time. Module 6 also tracks cost and latency in the eval report to identify expensive or slow responses.
8.it is a ai chatbot which works using rag . it uses a vector database where similar data values are stored in a vector . we use mcp to connect it over a server and a handbook is used to 
define certain rules based on which the models knowledge base works .