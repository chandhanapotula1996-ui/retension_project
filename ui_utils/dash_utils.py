import dash
from dash import dcc, html, Output, Input, State, dash_table
import pandas as pd
from io import StringIO
from datetime import datetime
import base64
import os
import plotly.graph_objects as go
from common.decorators import safe_callback
from common.logger import get_logger
# from ml_utils.preprocess import preprocess
from ml_utils.model_inference import inference_code

logger = get_logger(__name__)

@safe_callback
def parse_contents(contents, filename):

    try:
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        if filename.lower().endswith(('.txt', '.csv', '.json')):
            content_text = decoded.decode('utf-8')
            df = pd.read_csv(StringIO(content_text))
            df.to_csv(f"output_data/{filename}", index=False)
            logger.info(f"File {filename} saved to output_data/ directory.")
            # date_time = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            # os.makedirs(f"output_data/{date_time}", exist_ok=True)  # Ensure output directory exists
            # df.to_csv(f"output_data/{date_time}/{filename}", index=False)  # Save the file
            # preview = html.Pre(content_text[:1000])  # Preview first few rows
            #Preprocessing logic here
            # processed_data = preprocess.preprocess_data(df)
            # Call Model Inference
            df_pred = df.copy()
            predictions = inference_code(df_pred)

            df['Predictions'] = predictions
            df.to_csv(f"prediction_data/{filename}", index=False)

            preview = dash_table.DataTable(
                data=df[:5].to_dict('records'),
                columns=[{'name': i, 'id': i} for i in df.columns],
                style_table={'overflowX': 'auto'},
                style_cell={'textAlign': 'left', 'minWidth': '50px', 'width': '50px', 'maxWidth': '50px'},
                style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'})

        elif filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            preview = html.Img(src=contents, style={'max-width': '300px'})
        else:
            preview = html.Div('File type not previewable.')
        return html.Div([html.H4(filename),
                        html.Div([preview])], 
                        style = {'marginTop': 5})
    except (base64.binascii.Error, ValueError) as e:
        logger.error(f"Failed to decode base64 content: {e}")
    except FileNotFoundError as e:
        logger.error(f"File not found: {e}")
    except OSError as e:
        logger.error(f"OS error occurred: {e}")
    except Exception as e:
        logger.error(f"Error parsing contents: {e}")

@safe_callback
def read_files_and_plot(directory_path):
    try:
        logger.info("Function to return a plot to the callback")
        # Function to read files from a directory and plot data
        complete_data = pd.DataFrame()
        for file in os.listdir(directory_path):
            if file.endswith('.csv'):
                df = pd.read_csv(os.path.join(directory_path, file))
            complete_data = pd.concat([complete_data, df], ignore_index=True)

        #Plotting logic here
        # final_data = complete_data.groupby("Car_Name")["Present_Price"].mean().reset_index()
        data = go.Scatter(x = complete_data["age"], y = complete_data["income"], mode='markers')
        layout = go.Layout(title="Income by Age",
                        xaxis_title="Age",
                        yaxis_title="Income")
        fig = go.Figure(data = data, layout = layout)
        fig.update_layout(margin = dict(l=15, r=20, t=30, b=50),
                        height = 320,
                        title_font=dict(size=14,
                                        family='Arial'))
        return fig
    except FileNotFoundError as e:
        logger.error(f"File error: {e}")
        return go.Figure()
    except KeyError as e:
        logger.error(f"Data error: {e}")
        return go.Figure()
    except ValueError as e:
        logger.error(f"Value error: {e}")
        return go.Figure()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return go.Figure()
# def default_graph_table_func():
#     default_df = pd.read_csv("data/quikr car dataset.csv", index_col=False)
#     table = html.Div([dash_table.DataTable(
#         data=default_df[:10].to_dict('records'),
#         columns=[{'name': i, 'id': i} for i in default_df.columns],
#         style_table={'overflowX': 'auto'},
#         style_cell={'textAlign': 'left'},
#         style_header={'backgroundColor': 'lightgrey', 'fontWeight': 'bold'}
#         )])

#     final_data = default_df.groupby("name")["Price"].mean().reset_index().sort_values(by="Price", ascending=False)
#     data = go.Bar(x = final_data["name"], y = final_data["Price"])
#     layout = go.Layout(title="Average Price by Car Name",
#                        xaxis_title="Car Name",
#                        yaxis_title="Average Price")
#     fig = go.Figure(data = data, layout = layout)
#     fig.update_layout(margin = dict(l=15, r=20, t=30, b=50),
#                       height = 500,
#                       title_font=dict(size=14,
#                                       family='Arial'))
#     return table, fig
