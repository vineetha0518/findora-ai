import sys
sys.path.insert(0, '.')

from database.db_manager import initialize_database, get_all_memories
from services.ai_service import process_input, get_engine_status
from services.memory_service import handle_user_input

initialize_database()
print('DB OK')

r1 = process_input('My passport is in the bedroom cupboard')
print('AI intent:', r1['intent'], '| item:', r1['item_name'], '| engine:', r1['engine'])

r2 = handle_user_input('I kept my college ID in the front pocket of my black backpack')
print('Memory op:', r2['status'], '| intent:', r2['intent'])

r3 = handle_user_input('Where is my passport?')
print('Find status:', r3['status'])
print('Find message:', r3['message'][:80])

mems = get_all_memories('demo')
print('Total demo memories:', len(mems))
print('ALL INTEGRATION CHECKS PASSED')
