import re
import pandas as pd

def preprocess(data):
    # iOS format: [15/06/25, 10:11:55 PM]
    pattern = r'\[(\d{1,2}/\d{1,2}/\d{2,4},\s\d{1,2}:\d{2}:\d{2}\s?(?:AM|PM|am|pm)?)\]\s'
    
    messages = re.split(pattern, data)
    dates = re.findall(pattern, data)
    
    if len(messages) < 2:
        return pd.DataFrame()
    
    messages = messages[2::2]
    
    df = pd.DataFrame({'user_message': messages, 'message_date': dates})
    
    for fmt in ['%d/%m/%y, %I:%M:%S %p', '%d/%m/%Y, %I:%M:%S %p',
                '%m/%d/%y, %I:%M:%S %p', '%d/%m/%y, %H:%M:%S']:
        try:
            df['message_date'] = pd.to_datetime(df['message_date'], format=fmt)
            break
        except:
            continue
    
    df.rename(columns={'message_date': 'date'}, inplace=True)
    
    users = []
    messages_list = []
    for message in df['user_message']:
        entry = re.split(r'([\w\W]+?):\s', message)
        if entry[1:]:
            users.append(entry[1])
            messages_list.append(" ".join(entry[2:]))
        else:
            users.append('group_notification')
            messages_list.append(entry[0])
    
    df['user'] = users
    df['message'] = messages_list
    df.drop(columns=['user_message'], inplace=True)
    df = df[df['user'] != 'group_notification']
    df = df[df['date'].notna()]
    
    df['only_date'] = df['date'].dt.date
    df['year'] = df['date'].dt.year
    df['month_num'] = df['date'].dt.month
    df['month'] = df['date'].dt.month_name()
    df['day'] = df['date'].dt.day
    df['day_name'] = df['date'].dt.day_name()
    df['hour'] = df['date'].dt.hour
    df['minute'] = df['date'].dt.minute
    
    return df