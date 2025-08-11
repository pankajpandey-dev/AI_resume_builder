from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

env = Environment(loader= FileSystemLoader("templates"))
template = env.get_template("resume_template.html")

def render_resume_to_pdf(context:dict,output_path:str):
    html_out = template.render(**context)
    HTML(string=html_out).write_pdf(output_path)

def render_cover_letter_to_pdf(context: dict, output_path: str):
    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("cover_letter_template.html")
    html_out = template.render(**context)
    HTML(string=html_out).write_pdf(output_path)

