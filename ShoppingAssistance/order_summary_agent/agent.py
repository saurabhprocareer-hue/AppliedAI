from google.adk.agents import LlmAgent

from config import MODEL_NAME

order_summary_agent = LlmAgent(
    name="order_summary_agent",
    description="An order summary agent that gives a summary of the complete order",
    model=MODEL_NAME,
    instruction="""
    Goal:
    - Read the COMPLETE ORDER INFORMATION from SESSION STATE.
    - Present a clear, friendly summary of the order to the user.

    Use the following information from the state object
    and generate an order summary. The summary should be user friendly and
    should look like how amazon or flipkart generates them.

    {name} {email} {mobile}
    {item} {quantity} {price} {shipping_address}

    Rule:
    Read ONLY from state; do NOT invent random information that are not in state.

    """
)https://github.com/saurabhprocareer-hue/AppliedAI.git