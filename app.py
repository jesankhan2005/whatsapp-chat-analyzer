import streamlit as st
import preprocessor
import helper
import matplotlib.pyplot as plt
from wordcloud import WordCloud

st.set_page_config(page_title="WhatsApp Chat Analyzer", page_icon="💬", layout="wide")

st.sidebar.title("💬 WhatsApp Chat Analyzer")
st.sidebar.markdown("*by Jesan Khan*")

uploaded_file = st.sidebar.file_uploader("Upload WhatsApp Chat (.txt)", type=["txt"])

if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess(data)

    user_list = df['user'].unique().tolist()
    user_list.sort()
    user_list.insert(0, "Overall")

    selected_user = st.sidebar.selectbox("Show analysis for", user_list)

    if st.sidebar.button("Show Analysis"):

        num_messages, words, num_media = helper.fetch_stats(selected_user, df)

        st.title("📊 WhatsApp Chat Analysis")
        st.markdown("---")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("💬 Total Messages", num_messages)
        with col2:
            st.metric("📝 Total Words", words)
        with col3:
            st.metric("🖼️ Media Shared", num_media)

        st.markdown("---")

        st.subheader("📅 Monthly Timeline")
        timeline = helper.monthly_timeline(selected_user, df)
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(timeline['time'], timeline['message'], color='#00d4aa', linewidth=2, marker='o')
        ax.set_xlabel("Month")
        ax.set_ylabel("Messages")
        plt.xticks(rotation=45)
        plt.tight_layout()
        st.pyplot(fig)

        st.subheader("📆 Daily Timeline")
        daily = helper.daily_timeline(selected_user, df)
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(daily['only_date'], daily['message'], color='#e74c3c', linewidth=1.5)
        ax.set_xlabel("Date")
        ax.set_ylabel("Messages")
        plt.tight_layout()
        st.pyplot(fig)

        st.subheader("🗓️ Activity Map")
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Most Busy Day**")
            busy_day = helper.week_activity(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_day.index, busy_day.values, color='#9b59b6')
            plt.xticks(rotation=45)
            plt.tight_layout()
            st.pyplot(fig)

        with col2:
            st.markdown("**Most Busy Month**")
            busy_month = helper.month_activity(selected_user, df)
            fig, ax = plt.subplots()
            ax.bar(busy_month.index, busy_month.values, color='#e67e22')
            plt.xticks(rotation=45)
            plt.tight_layout()
            st.pyplot(fig)

        if selected_user == 'Overall':
            st.subheader("👥 Most Active Users")
            x, df_percent = helper.most_busy_users(df)
            col1, col2 = st.columns(2)
            with col1:
                fig, ax = plt.subplots()
                ax.bar(x.index, x.values, color='#3498db')
                plt.xticks(rotation=45)
                plt.tight_layout()
                st.pyplot(fig)
            with col2:
                st.dataframe(df_percent)

        st.subheader("☁️ Word Cloud")
        text = helper.get_wordcloud_text(selected_user, df)
        if text.strip():
            wc = WordCloud(width=600, height=300, background_color='black', colormap='Set2').generate(text)
            fig, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wc, interpolation='bilinear')
            ax.axis('off')
            st.pyplot(fig)

        st.subheader("😊 Emoji Analysis")
        emoji_df = helper.get_emojis(selected_user, df)
        if not emoji_df.empty:
            col1, col2 = st.columns(2)
            with col1:
                st.dataframe(emoji_df)
            with col2:
                fig, ax = plt.subplots()
                ax.pie(emoji_df['Count'], labels=emoji_df['Emoji'], autopct='%1.1f%%')
                st.pyplot(fig)
        else:
            st.info("No emojis found!")

else:
    st.title("💬 WhatsApp Chat Analyzer")
    st.markdown("### by Jesan Khan")
    st.info("👈 Upload a WhatsApp chat file from the sidebar to get started!")
    st.markdown("""
**How to export WhatsApp chat:**
1. Open WhatsApp
2. Go to any chat
3. Tap Menu → More → Export Chat
4. Select Without Media
5. Save the .txt file
6. Upload it here!
    """)