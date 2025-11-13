import dash
from flask import Flask
from dash import dcc, html, Output, Input, State, dash_table, no_update
import plotly.graph_objects as go
import pandas as pd
from common.logger import get_logger
from common.decorators import safe_callback
from ui_utils.dash_utils import parse_contents, read_files_and_plot
from common.global_exception_handler import handle_global_exception
from common.settings import get_settings

# Flask server
server = Flask(__name__)

# Register global handler for Flask-level exceptions
@server.errorhandler(Exception)
def flask_error_handler(e):
    return handle_global_exception(e)

# Initialize Dash app
app = dash.Dash(__name__, server=server)
app.title = f"My Dash App ({get_settings().app_environment_name})"

logger = get_logger(__name__)


HIDDEN = {"display": "none"}
LEFT_BOX_STYLE = {
   "flex": "1", "border": "1px solid #ccc", "padding": "10px",
   "borderRadius": "8px", "minHeight": "310px"
}
RIGHT_BOX_STYLE = {
   "flex": "1", "border": "1px solid #ccc", "paddingTop": "0px",
   "borderRadius": "8px", "minHeight": "330px"
}

# def get_request_id():
#     # Check if client sends a "Request-Id" header
#     if "Request-Id" in request.headers:
#         return request.headers["Request-Id"]
#     else:
#         # Otherwise, generate a new one
#         return str(uuid.uuid4())


app.layout = html.Div([
   html.H2("Upload Files", style={'textAlign': 'center'}),
   dcc.Upload(
       id='upload-data',
       children=html.Div(['Drag and Drop or ', html.A('Select Files')], style={'textAlign': 'center'}),
       style={'width': '100%', 'height': '100px', 'lineHeight': '100px',
              'borderWidth': '2px', 'borderStyle': 'dashed', 'borderRadius': '8px',
              'textAlign': 'center', 'margin': '15px'},
       multiple=True
   ),
   logger.info("File upload component initialized."),
   html.Div([
       # LEFT: parsed file info
       html.Div(id='output-box', style={**LEFT_BOX_STYLE, **HIDDEN},
                children=html.Div(id='output-files')),
       # RIGHT: graph
       html.Div(id='graph-box', style={**RIGHT_BOX_STYLE, **HIDDEN},
                children=dcc.Graph(id="data-graph", config={"displayModeBar": False}))
   ], style={"display": "flex", "flexDirection": "row", "gap": "20px", "alignItems": "flex-start"})
])
@app.callback(
    Output('output-box', 'style'),
    Output('output-files', 'children'),
    Output('graph-box', 'style'),
    Output('data-graph', 'figure'),
    Input('upload-data', 'contents'),
    State('upload-data', 'filename'),
    prevent_initial_call=True
)
@safe_callback
def update_output(list_of_contents, list_of_names):
    try:
        # Case 1: No files uploaded
        if not list_of_contents:
            return HIDDEN, "Please upload files to continue.", HIDDEN, no_update

        # Case 2: Parse uploaded files
        children = [parse_contents(c, n) for c, n in zip(list_of_contents, list_of_names)]

        # Case 3: Build figure
        fig = read_files_and_plot("output_data/")

        # Case 4: Show both panels
        return LEFT_BOX_STYLE, children, RIGHT_BOX_STYLE, fig

    except FileNotFoundError as e:
        logger.error(f"Uploaded file not found: {e}")
        handle_global_exception(e)
        return LEFT_BOX_STYLE, html.Div("Uploaded file not found. Please try again.", style={'color': 'red'}), HIDDEN, no_update

    except pd.errors.ParserError as e:
        logger.error(f"Failed to parse CSV: {e}")
        handle_global_exception(e)
        return LEFT_BOX_STYLE, html.Div("Failed to parse CSV. Check the file format.", style={'color': 'red'}), HIDDEN, no_update

    except KeyError as e:
        logger.error(f"Missing required column: {e}")
        handle_global_exception(e)
        return LEFT_BOX_STYLE, html.Div(f"Missing required column: {e}", style={'color': 'red'}), HIDDEN, no_update

    except ValueError as e:
        logger.error(f"Value error: {e}")
        handle_global_exception(e)
        return LEFT_BOX_STYLE, html.Div(f"Value error: {e}", style={'color': 'red'}), HIDDEN, no_update

    except Exception as e:
        # Generic fallback for unexpected errors
        handle_global_exception(e)
        return LEFT_BOX_STYLE, html.Div(f"Unexpected error occurred: {e}", style={'color': 'red'}), HIDDEN, no_update

if __name__ == '__main__':
   app.run(debug=True)