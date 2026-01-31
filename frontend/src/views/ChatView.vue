<template>
	<div class="chat-container">
		<!-- 侧边栏：对话列表 -->
		<div class="sidebar">
			<div class="sidebar-header">
				<div class="brand">BioCS</div>
				<div class="header-buttons">
					<el-row>
						<el-button class="data-btn" :icon="Data.FolderOpened" @click="Data.handleDataManagement">
							{{ $t('nav.dataManagement') }}
						</el-button>
					</el-row>
					<el-row>
						<el-button class="new-chat" type="primary" :icon="Data.Plus" @click="Data.handleNewConversation">
							{{ $t('chat.newConversation') }}
						</el-button>
					</el-row>
				</div>
			</div>

			<div class="sidebar-section">
				<div class="section-title">
					<el-icon><Data.ChatLineRound /></el-icon>
					<span>{{ $t('chat.historyMessages') }}</span>
				</div>
				<div class="conversation-list">
					<div
						v-for="(conv, index) in (Data.chatStore.conversations || []).filter(Boolean)"
						:key="conv?.id ?? index"
						class="conversation-item"
						:class="{ active: Data.currentConversation.value?.id === conv?.id }"
						@click="conv?.id && Data.handleSelectConversation(conv.id)"
					>
						<div class="conv-info">
							<div class="conv-title">{{ conv.title }}</div>
							<div class="conv-meta">
								<span>{{ $t('chat.messagesCount', { n: conv.message_count }) }}</span>
								<span>{{ Data.formatDate(conv.updated_at) }}</span>
							</div>
						</div>
						<el-button
							:icon="Data.Delete"
							type="danger"
							text
							@click.stop="Data.handleDeleteConversation(conv.id)"
						/>
					</div>
				</div>
			</div>

			<div class="sidebar-footer">
				<el-dropdown
					class="user-dropdown"
					popper-class="user-dropdown-popper"
					@command="Data.handleUserAction"
				>
					<div class="user-info">
						<el-avatar :size="32">{{ Data.authStore.user?.username?.[0] || 'U' }}</el-avatar>
						<span>{{ Data.authStore.user?.username || 'User' }}</span>
					</div>
					<template #dropdown>
						<el-dropdown-menu class="user-dropdown-menu">
							<el-dropdown-item command="profile">{{ $t('auth.profile') }}</el-dropdown-item>
							<el-dropdown-item command="logout" divided>{{ $t('common.logout') }}</el-dropdown-item>
						</el-dropdown-menu>
					</template>
				</el-dropdown>
			</div>
		</div>

		<!-- 主内容区：聊天界面 -->
		<div class="main-content">
			<!-- 右上角语言切换 -->
			<div class="language-switcher-top-right">
				<LanguageSwitcher />
			</div>
			
			<div v-if="Data.currentConversation.value" class="chat-area">
				<!-- 消息列表 -->
				<div class="messages-container" ref="messagesContainer">
					<div
						v-for="message in (Data.currentConversation.value?.messages || [])"
						:key="message.id"
						class="message"
						:class="message.role"
					>
						<div class="message-content">
							<div class="message-header">
								<strong :class="{ 'user-name': message.role === 'user' }">{{ message.role === 'user' ? (Data.authStore.user?.username || '你') : 'BioCS' }}</strong>
								<span class="message-time">{{ Data.formatDate(message.created_at) }}</span>
							</div>
							<div
								v-if="message.role === 'assistant'"
								class="markdown-body"
								v-html="Data.renderMarkdown(message.content)"
							/>
							<div v-else class="message-text">
								{{ message.content }}
							</div>

							<!-- 结果文件 -->
							<div v-if="message.result_files?.length" class="result-files">
								<div class="files-header">
									<el-icon><Data.Document /></el-icon>
									<span>{{ $t('chat.resultFiles') }} ({{ message.result_files.length }})</span>
								</div>
								<div class="file-list">
									<div
										v-for="file in message.result_files"
										:key="file.id"
										class="file-item"
									>
										<el-icon><component :is="Data.getFileIcon(file.file_type)" /></el-icon>
										<div class="file-info">
											<div class="file-name">{{ file.name }}</div>
											<div class="file-meta">
												{{ file.file_type }} · {{ Data.formatFileSize(file.size) }}
											</div>
										</div>
										<el-button
											:icon="Data.Download"
											type="primary"
											text
											@click="Data.handleDownloadFile(file)"
										>
											下载
										</el-button>
									</div>
								</div>
							</div>
						</div>
					</div>

					<!-- 加载中提示 -->
					<div v-if="Data.chatStore.sending" class="message assistant">
						<div class="message-content">
							<div class="message-header">
								<strong>BioCS</strong>
							</div>
							<div class="loading-indicator">
								<el-icon class="is-loading"><Data.Loading /></el-icon>
								<span>正在思考...</span>
							</div>
						</div>
					</div>
				</div>

				<!-- 输入区域 -->
				<div class="input-area">
					<!-- 附件预览 -->
					<div v-if="Data.attachments.value.length > 0" class="attachments-preview">
						<div
							v-for="attachment in Data.attachments.value"
							:key="attachment.id"
							class="attachment-item"
						>
							<div v-if="attachment.type === 'image' || attachment.type === 'screenshot'" class="attachment-image">
								<img v-if="attachment.preview" :src="attachment.preview" :alt="attachment.name" />
								<el-icon v-else><Data.Picture /></el-icon>
							</div>
							<div v-else class="attachment-file">
								<el-icon><Data.Document /></el-icon>
							</div>
							<div class="attachment-info">
								<div class="attachment-name">{{ attachment.name }}</div>
								<div class="attachment-size">{{ Data.formatAttachmentSize(attachment.size) }}</div>
							</div>
							<el-button
								:icon="Data.Close"
								text
								type="danger"
								size="small"
								@click="Data.handleRemoveAttachment(attachment.id)"
							/>
						</div>
					</div>

					<div style="position: relative;">
						<el-input
							ref="inputRef"
							v-model="Data.inputMessage.value"
							type="textarea"
							:rows="3"
							:placeholder="$t('chat.inputPlaceholder', { at: '@' })"
							@keydown.enter.exact.prevent="Data.handleSendMessage"
							@keydown.enter.shift.exact="Data.inputMessage.value += '\n'"
							@input="Data.handleInputChange"
							@blur="Data.handleInputBlur"
							@paste="Data.handlePaste"
						/>

						<!-- @ 提及下拉菜单 -->
						<div v-if="Data.mentionDropdownVisible.value && Data.matchedFiles.value.length > 0" class="mention-dropdown">
							<div class="mention-header">{{ $t('chat.mentionFiles') }}</div>
							<div
								v-for="file in Data.matchedFiles.value"
								:key="file.id"
								class="mention-item"
								@click="Data.handleSelectMentionFile(file)"
							>
								<el-icon><Data.Document /></el-icon>
								<span class="mention-filename">{{ file.filename }}</span>
								<span class="mention-path">{{ file.filepath }}</span>
							</div>
						</div>
					</div>

					<div class="input-actions">
						<div class="action-buttons">
							<el-button
								:icon="Data.Paperclip"
								text
								@click="Data.handleAttachmentClick"
								:title="$t('chat.uploadAttachment')"
							/>
							<span class="input-hint">{{ $t('chat.inputHint', { at: '@' }) }}</span>
						</div>
						<el-button
							type="primary"
							:icon="Data.Position"
							:loading="Data.chatStore.sending"
							:disabled="Data.isInputEmpty()"
							@click="Data.handleSendMessage"
						>
							{{ $t('chat.send') }}
						</el-button>
					</div>
				</div>
			</div>

			<!-- 空状态 -->
			<div v-else class="empty-state">
				<div class="hero">
					<div class="hero-logo">BioCS</div>
					<div class="hero-title">{{ $t('chat.welcomeTitle') }}</div>
					<div class="hero-desc">
						{{ $t('chat.welcomeDesc') }}
					</div>
				</div>
				<div class="empty-input">
					<!-- 附件预览 -->
					<div v-if="Data.attachments.value.length > 0" class="attachments-preview">
						<div
							v-for="attachment in Data.attachments.value"
							:key="attachment.id"
							class="attachment-item"
						>
							<div v-if="attachment.type === 'image' || attachment.type === 'screenshot'" class="attachment-image">
								<img v-if="attachment.preview" :src="attachment.preview" :alt="attachment.name" />
								<el-icon v-else><Data.Picture /></el-icon>
							</div>
							<div v-else class="attachment-file">
								<el-icon><Data.Document /></el-icon>
							</div>
							<div class="attachment-info">
								<div class="attachment-name">{{ attachment.name }}</div>
								<div class="attachment-size">{{ Data.formatAttachmentSize(attachment.size) }}</div>
							</div>
							<el-button
								:icon="Data.Close"
								text
								type="danger"
								size="small"
								@click="Data.handleRemoveAttachment(attachment.id)"
							/>
						</div>
					</div>

					<div style="position: relative;">
						<el-input
							ref="inputRef"
							v-model="Data.inputMessage.value"
							type="textarea"
							:rows="3"
							:placeholder="$t('chat.inputPlaceholder', { at: '@' })"
							@keydown.enter.exact.prevent="Data.handleSendMessage"
							@keydown.enter.shift.exact="Data.inputMessage.value += '\n'"
							@input="Data.handleInputChange"
							@blur="Data.handleInputBlur"
							@paste="Data.handlePaste"
						/>

						<!-- @ 提及下拉菜单 -->
						<div v-if="Data.mentionDropdownVisible.value && Data.matchedFiles.value.length > 0" class="mention-dropdown">
							<div class="mention-header">{{ $t('chat.mentionFiles') }}</div>
							<div
								v-for="file in Data.matchedFiles.value"
								:key="file.id"
								class="mention-item"
								@click="Data.handleSelectMentionFile(file)"
							>
								<el-icon><Data.Document /></el-icon>
								<span class="mention-filename">{{ file.filename }}</span>
								<span class="mention-path">{{ file.filepath }}</span>
							</div>
						</div>
					</div>

					<div class="input-actions">
						<div class="action-buttons">
							<el-button
								:icon="Data.Paperclip"
								text
								@click="Data.handleAttachmentClick"
								:title="$t('chat.uploadAttachment')"
							/>
							<span class="input-hint">{{ $t('chat.inputHint', { at: '@' }) }}</span>
						</div>
						<el-button
							type="primary"
							:icon="Data.Position"
							:loading="Data.chatStore.sending"
							:disabled="Data.isInputEmpty()"
							@click="Data.handleSendMessage"
						>
							{{ $t('chat.send') }}
						</el-button>
					</div>
				</div>
			</div>

			<!-- 统一的隐藏文件输入 -->
			<input
				ref="fileInputRef"
				type="file"
				multiple
				style="display: none"
				@change="Data.handleFileSelect"
			/>
		</div>
	</div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { useChatViewSetup } from './ChatView'
import LanguageSwitcher from '@/components/LanguageSwitcher.vue'

const Data = useChatViewSetup()
const inputRef = ref()
const fileInputRef = ref()

// 同步本地 inputRef 到 composable
watch(inputRef, (newVal) => {
	if (newVal) {
		Data.inputRef.value = newVal
	}
})

// 同步本地 fileInputRef 到 composable
watch(fileInputRef, (newVal) => {
	if (newVal) {
		Data.fileInputRef.value = newVal
	}
})
</script>

<style scoped lang="scss">
@import './ChatView.scss';
</style>
