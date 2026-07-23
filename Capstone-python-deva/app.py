import gradio as gr
import store

def add_expense(title, amount, category):
    store.add(title, amount, category)
    return store.list_all()

def show_all():
    return store.list_all()

def delete_expense(index):
    return store.delete(index)

with gr.Blocks(title="My Expense Tracker") as demo:
    gr.Markdown("## 💸 Expense Tracker — Capstone Project")

    with gr.Row():
        title = gr.Textbox(label="Title")
        amount = gr.Number(label="Amount")
        category = gr.Dropdown(["food", "travel", "bills", "fun"], label="Category")
        add_btn = gr.Button("Add Expense")

    output = gr.Textbox(label="Your expenses", lines=10)

    with gr.Row():
        index = gr.Number(label="Delete by index (0-based)")
        del_btn = gr.Button("Delete Expense")

    show_btn = gr.Button("Show All")

    add_btn.click(add_expense, [title, amount, category], output)
    show_btn.click(show_all, None, output)
    del_btn.click(delete_expense, [index], output)

if __name__ == "__main__":
    demo.launch()
