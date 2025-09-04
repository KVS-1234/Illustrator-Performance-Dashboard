import streamlit as st
import pandas as pd
import plotly.express as px

# Set the page configuration for a wide layout
st.set_page_config(layout="wide")

# Title of the dashboard
st.title('Illustrator Performance Dashboard')
st.markdown('### Insights and Visualizations from Illustrator Data')

# File uploader widget
st.markdown('### Upload your Excel or CSV file to get started')
uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx'])

# Define the required columns to validate the uploaded file
REQUIRED_COLUMNS = [
    'Illustrator Name', 'Story Slides', 'Normal Illustrations', 'Total Count', 
    'Tenure (Months)', 'Per Week Illustrations', 'Per Day Illustrations', 'Rank'
]

# Function to normalize column names
def clean_column_names(df):
    """
    Cleans up column names by removing whitespace and making them consistent.
    """
    df.columns = df.columns.str.strip().str.replace(r'\s+', ' ', regex=True)
    return df

if uploaded_file is not None:
    try:
        # Check file type and read the data
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith('.xlsx'):
            df = pd.read_excel(uploaded_file)
        
        # Clean column names to handle potential whitespace issues
        df = clean_column_names(df)

        # Check for required columns again after cleaning
        if not all(col in df.columns for col in REQUIRED_COLUMNS):
            missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
            st.error(f"The uploaded file is missing the following required columns: {', '.join(missing_cols)}")
            st.error("Please ensure the column headers in your file exactly match the list.")
        else:
            st.success("File uploaded successfully! The dashboard is now updated with your data.")
            
            # --- Visualizations Section ---
            st.header('Key Performance Indicators (KPIs)')
            
            # Create tabs for cleaner navigation
            tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["Total Count", "Story Slides", "Normal Illustrations", "Per Week Illustrations", "Per Day Illustrations", "Total Count Contribution"])

            with tab1:
                st.subheader('Total Count')
                fig_total_count = px.bar(df, x='Illustrator Name', y='Total Count', title='Total Illustrations Count',
                                         color='Illustrator Name', labels={'Illustrator Name': 'Illustrator', 'Total Count': 'Total Illustrations'},
                                         hover_data=['Tenure (Months)', 'Per Week Illustrations'])
                st.plotly_chart(fig_total_count, use_container_width=True)

            with tab2:
                st.subheader('Story Slides')
                fig_story = px.bar(df, x='Illustrator Name', y='Story Slides', title='Story Slides per Illustrator',
                                   color='Illustrator Name', labels={'Illustrator Name': 'Illustrator', 'Story Slides': 'Story Slides'})
                st.plotly_chart(fig_story, use_container_width=True)

            with tab3:
                st.subheader('Normal Illustrations')
                fig_normal = px.bar(df, x='Illustrator Name', y='Normal Illustrations', title='Normal Illustrations per Illustrator',
                                    color='Illustrator Name', labels={'Illustrator Name': 'Illustrator', 'Normal Illustrations': 'Normal Illustrations'})
                st.plotly_chart(fig_normal, use_container_width=True)

            with tab4:
                st.subheader('Per Week Illustrations')
                fig_week = px.bar(df, x='Illustrator Name', y='Per Week Illustrations', title='Illustrations per Week per Illustrator',
                                  color='Illustrator Name', labels={'Illustrator Name': 'Illustrator', 'Per Week Illustrations': 'Per Week Illustrations'})
                st.plotly_chart(fig_week, use_container_width=True)

            with tab5:
                st.subheader('Per Day Illustrations')
                fig_day = px.bar(df, x='Illustrator Name', y='Per Day Illustrations', title='Illustrations per Day per Illustrator',
                                 color='Illustrator Name', labels={'Illustrator Name': 'Illustrator', 'Per Day Illustrations': 'Per Day Illustrations'})
                st.plotly_chart(fig_day, use_container_width=True)
            
            with tab6:
                st.subheader('Total Count Contribution by Illustrator')
                fig_pie_total = px.pie(df, values='Total Count', names='Illustrator Name', title='Percentage Contribution of Total Illustrations by Illustrator')
                st.plotly_chart(fig_pie_total, use_container_width=True)
            
            # --- Individual Performance Analysis ---
            st.header('Individual Illustrator Performance')
            st.markdown('Select an illustrator to view their performance metrics on a single graph.')
            
            illustrator_list = df['Illustrator Name'].tolist()
            selected_illustrator = st.selectbox('Choose an Illustrator', illustrator_list)
            
            if selected_illustrator:
                individual_df = df[df['Illustrator Name'] == selected_illustrator].iloc[0]
            
                individual_metrics_df = pd.DataFrame({
                    'Metric': ['Story Slides', 'Normal Illustrations', 'Total Count', 'Per Week Illustrations', 'Per Day Illustrations'],
                    'Value': [
                        individual_df['Story Slides'], 
                        individual_df['Normal Illustrations'],
                        individual_df['Total Count'], 
                        individual_df['Per Week Illustrations'],
                        individual_df['Per Day Illustrations']
                    ]
                })
            
                fig_individual = px.bar(individual_metrics_df, x='Value', y='Metric', orientation='h', 
                                         title=f'Performance Metrics for {selected_illustrator}',
                                         labels={'Value': 'Value', 'Metric': 'Performance Metric'},
                                         color='Metric')
                st.plotly_chart(fig_individual, use_container_width=True)
            
            # --- Top Performers Ranking (Tenure > 12) ---
            st.header('Top Performers Ranking')
            st.markdown('Ranking of illustrators with a tenure of more than 12 months based on their Total Count.')

            filtered_df = df[df['Tenure (Months)'] > 12].copy()
            
            if filtered_df.empty:
                st.info("No illustrators found with more than 12 months of tenure.")
            else:
                ranked_df = filtered_df.sort_values(by='Total Count', ascending=False)
                
                fig_ranking = px.bar(ranked_df, 
                                     x='Illustrator Name', 
                                     y='Total Count', 
                                     color='Illustrator Name', 
                                     title='Top Performers (Tenure > 12 Months)',
                                     labels={'Illustrator Name': 'Illustrator', 'Total Count': 'Total Illustrations'})
                st.plotly_chart(fig_ranking, use_container_width=True)
                
                st.subheader("Ranked Data Table")
                st.table(ranked_df[['Illustrator Name', 'Tenure (Months)', 'Total Count', 'Story Slides', 'Normal Illustrations']])
                
            # --- New Insight: Advanced Top Performers Analysis ---
            st.header('Advanced Top Performers Insight')
            st.markdown('A detailed look at top performers with a tenure of 12 or more months, visualizing their performance metrics.')

            top_performers = df[df['Tenure (Months)'] >= 12]
            if not top_performers.empty:
                # Sort by rank to ensure the table and plot are in the correct order
                top_performers_ranked = top_performers.sort_values(by='Rank')
                
                # Create a bar chart showing tenure sorted by rank
                fig_advanced = px.bar(top_performers_ranked,
                                      x='Illustrator Name',
                                      y='Tenure (Months)',
                                      color='Illustrator Name',
                                      hover_data=['Per Day Illustrations', 'Per Week Illustrations'],
                                      title='Rank-wise Tenure for Top Performers',
                                      labels={'Illustrator Name': 'Illustrator', 'Tenure (Months)': 'Tenure (Months)'})
                fig_advanced.update_xaxes(categoryorder='array', categoryarray=top_performers_ranked['Illustrator Name'])
                st.plotly_chart(fig_advanced, use_container_width=True)
                
                st.markdown('**Top Performers Data (Tenure ≥ 12 Months)**')
                st.table(top_performers_ranked[['Illustrator Name', 'Tenure (Months)', 'Per Week Illustrations', 'Per Day Illustrations', 'Rank']])
            else:
                st.info("No illustrators with a tenure of 12 or more months were found.")


    except Exception as e:
        st.error(f"An error occurred: {e}")
        st.error("Please ensure your uploaded file has the correct columns and data format.")
        st.info("The required columns are: 'Illustrator Name', 'Story Slides', 'Normal Illustrations', 'Total Count', 'Tenure (Months)', 'Per Week Illustrations', 'Per Day Illustrations', 'Rank'")
        
else:
    st.info("Please upload your data file to see the visualizations.")