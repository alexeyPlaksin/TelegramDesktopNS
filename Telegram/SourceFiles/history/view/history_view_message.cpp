// AUTOSPLIT: fragments are in parts/history_view_message/
/*
This file is part of Telegram Desktop,
the official desktop application for the Telegram messaging service.

For license and copyright information please follow this link:
https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL
*/
#include "history/view/history_view_message.h"

#include "api/api_suggest_post.h"
#include "base/unixtime.h"
#include "core/click_handler_types.h" // ClickHandlerContext
#include "core/ui_integration.h"
#include "history/view/history_view_cursor_state.h"
#include "history/history_item_components.h"
#include "history/history_item_helpers.h"
#include "history/view/media/history_view_media_generic.h"
#include "history/view/media/history_view_web_page.h"
#include "history/view/media/history_view_suggest_decision.h"
#include "history/view/reactions/history_view_reactions.h"
#include "history/view/reactions/history_view_reactions_button.h"
#include "history/view/history_view_group_call_bar.h" // UserpicInRow.
#include "history/view/history_view_reply.h"
#include "history/view/history_view_view_button.h" // ViewButton.
#include "history/history.h"
#include "boxes/premium_preview_box.h"
#include "boxes/share_box.h"
#include "ui/effects/glare.h"
#include "ui/effects/reaction_fly_animation.h"
#include "ui/text/text_utilities.h"
#include "ui/text/text_extended_data.h"
#include "ui/power_saving.h"
#include "ui/rect.h"
#include "ui/round_rect.h"
#include "data/components/factchecks.h"
#include "data/components/sponsored_messages.h"
#include "data/data_session.h"
#include "data/data_user.h"
#include "data/data_channel.h"
#include "data/data_forum_topic.h"
#include "data/data_message_reactions.h"
#include "lang/lang_keys.h"
#include "mainwidget.h"
#include "main/main_session.h"
#include "settings/settings_premium.h"
#include "ui/text/text_options.h"
#include "ui/painter.h"
#include "window/themes/window_theme.h" // IsNightMode.
#include "window/window_session_controller.h"
#include "apiwrap.h"
#include "styles/style_chat.h"
#include "styles/style_chat_helpers.h"
#include "styles/style_dialogs.h"

namespace HistoryView {
namespace {

constexpr auto kPlayStatusLimit = 2;
const auto kPsaTooltipPrefix = "cloud_lng_tooltip_psa_";

#include "parts/history_view_message/history_view_message__type_KeyboardStyle_62-105.inc"

#include "parts/history_view_message/history_view_message__fn_KeyboardStyle_107-117.inc"

#include "parts/history_view_message/history_view_message__fn_startPaint_119-125.inc"

#include "parts/history_view_message/history_view_message__fn_textStyle_127-129.inc"

#include "parts/history_view_message/history_view_message__fn_repaint_131-133.inc"

#include "parts/history_view_message/history_view_message__fn_buttonRounding_135-154.inc"

#include "parts/history_view_message/history_view_message__fn_paintButtonBg_156-212.inc"

#include "parts/history_view_message/history_view_message__fn_paintButtonIcon_214-239.inc"

#include "parts/history_view_message/history_view_message__fn_paintButtonLoading_241-317.inc"

#include "parts/history_view_message/history_view_message__fn_minButtonWidth_319-340.inc"

#include "parts/history_view_message/history_view_message__fn_FastForwardText_342-344.inc"

#include "parts/history_view_message/history_view_message__fn_FastReplyText_346-348.inc"

#include "parts/history_view_message/history_view_message__fn_ShowFastForwardFor_350-353.inc"

#include "parts/history_view_message/history_view_message__fn_MakeTopicButtonLink_355-370.inc"

#include "parts/history_view_message/history_view_message__type_SecondRightAction_372-375.inc"

} // namespace

#include "parts/history_view_message/history_view_message__type_Message_379-386.inc"

#include "parts/history_view_message/history_view_message__type_Message_388-393.inc"

#include "parts/history_view_message/history_view_message__type_Message_395-400.inc"

LogEntryOriginal::LogEntryOriginal() = default;

#include "parts/history_view_message/history_view_message__fn_LogEntryOriginal_404-406.inc"

#include "parts/history_view_message/history_view_message__fn_operator__408-411.inc"

LogEntryOriginal::~LogEntryOriginal() = default;

#include "parts/history_view_message/history_view_message__fn_Message_415-451.inc"

#include "parts/history_view_message/history_view_message__fn__Message_453-459.inc"

#include "parts/history_view_message/history_view_message__fn_refreshSuggestedInfo_461-479.inc"

#include "parts/history_view_message/history_view_message__fn_initPaidInformation_481-533.inc"

#include "parts/history_view_message/history_view_message__fn_refreshRightBadge_535-594.inc"

#include "parts/history_view_message/history_view_message__fn_applyGroupAdminChanges_596-602.inc"

#include "parts/history_view_message/history_view_message__fn_animateReaction_604-655.inc"

#include "parts/history_view_message/history_view_message__fn_animateEffect_657-737.inc"

#include "parts/history_view_message/history_view_message__fn_takeEffectAnimation_739-742.inc"

#include "parts/history_view_message/history_view_message__fn_effectIconGeometry_744-825.inc"

#include "parts/history_view_message/history_view_message__fn_performCountOptimalSize_827-1092.inc"

#include "parts/history_view_message/history_view_message__fn_refreshTopicButton_1094-1124.inc"

#include "parts/history_view_message/history_view_message__fn_marginTop_1126-1146.inc"

#include "parts/history_view_message/history_view_message__fn_marginBottom_1148-1150.inc"

#include "parts/history_view_message/history_view_message__fn_draw_1152-1713.inc"

#include "parts/history_view_message/history_view_message__fn_paintCommentsButton_1715-1838.inc"

#include "parts/history_view_message/history_view_message__fn_paintFromName_1840-1974.inc"

#include "parts/history_view_message/history_view_message__fn_paintTopicButton_1976-2039.inc"

#include "parts/history_view_message/history_view_message__fn_paintForwardedInfo_2041-2100.inc"

#include "parts/history_view_message/history_view_message__fn_paintReplyInfo_2102-2117.inc"

#include "parts/history_view_message/history_view_message__fn_paintViaBotIdInfo_2119-2133.inc"

#include "parts/history_view_message/history_view_message__fn_paintText_2135-2171.inc"

#include "parts/history_view_message/history_view_message__fn_pointState_2173-2254.inc"

#include "parts/history_view_message/history_view_message__fn_displayFromPhoto_2256-2258.inc"

#include "parts/history_view_message/history_view_message__fn_clickHandlerPressedChanged_2260-2309.inc"

#include "parts/history_view_message/history_view_message__fn_toggleCommentsButtonRipple_2311-2325.inc"

#include "parts/history_view_message/history_view_message__fn_toggleRightActionRipple_2327-2348.inc"

#include "parts/history_view_message/history_view_message__fn_toggleReplyRipple_2350-2370.inc"

#include "parts/history_view_message/history_view_message__fn_bottomRippleMask_2372-2439.inc"

#include "parts/history_view_message/history_view_message__fn_createCommentsButtonRipple_2441-2448.inc"

#include "parts/history_view_message/history_view_message__fn_toggleTopicButtonRipple_2450-2463.inc"

#include "parts/history_view_message/history_view_message__fn_createTopicButtonRipple_2465-2487.inc"

#include "parts/history_view_message/history_view_message__fn_hasHeavyPart_2489-2493.inc"

#include "parts/history_view_message/history_view_message__fn_unloadHeavyPart_2495-2502.inc"

#include "parts/history_view_message/history_view_message__fn_hasFromPhoto_2504-2550.inc"

#include "parts/history_view_message/history_view_message__fn_textState_2552-2813.inc"

#include "parts/history_view_message/history_view_message__fn_getStateCommentsButton_2815-2839.inc"

#include "parts/history_view_message/history_view_message__fn_createGoToCommentsLink_2841-2861.inc"

#include "parts/history_view_message/history_view_message__fn_getStateFromName_2863-2943.inc"

#include "parts/history_view_message/history_view_message__fn_ensureFromNameStatusLink_2945-2958.inc"

#include "parts/history_view_message/history_view_message__fn_getStateTopicButton_2960-2989.inc"

#include "parts/history_view_message/history_view_message__fn_getStateForwardedInfo_2991-3048.inc"

#include "parts/history_view_message/history_view_message__fn_psaTooltipLink_3050-3075.inc"

#include "parts/history_view_message/history_view_message__fn_psaTooltipToggled_3077-3090.inc"

#include "parts/history_view_message/history_view_message__fn_getStateReplyInfo_3092-3116.inc"

#include "parts/history_view_message/history_view_message__fn_getStateViaBotIdInfo_3118-3133.inc"

#include "parts/history_view_message/history_view_message__fn_getStateText_3135-3154.inc"

// Forward to media.
#include "parts/history_view_message/history_view_message__fn_updatePressed_3157-3215.inc"

#include "parts/history_view_message/history_view_message__fn_selectedText_3217-3270.inc"

#include "parts/history_view_message/history_view_message__fn_selectedQuote_3272-3295.inc"

#include "parts/history_view_message/history_view_message__fn_selectionFromQuote_3297-3321.inc"

#include "parts/history_view_message/history_view_message__fn_adjustSelection_3323-3404.inc"

#include "parts/history_view_message/history_view_message__fn_reactionButtonParameters_3406-3452.inc"

#include "parts/history_view_message/history_view_message__fn_reactionsOptimalWidth_3454-3456.inc"

#include "parts/history_view_message/history_view_message__fn_drawInfo_3458-3510.inc"

#include "parts/history_view_message/history_view_message__fn_bottomInfoTextState_3512-3539.inc"

#include "parts/history_view_message/history_view_message__fn_infoWidth_3541-3543.inc"

#include "parts/history_view_message/history_view_message__fn_bottomInfoFirstLineWidth_3545-3547.inc"

#include "parts/history_view_message/history_view_message__fn_bottomInfoIsWide_3549-3554.inc"

#include "parts/history_view_message/history_view_message__fn_isSignedAuthorElided_3556-3558.inc"

#include "parts/history_view_message/history_view_message__fn_embedReactionsInBubble_3560-3562.inc"

#include "parts/history_view_message/history_view_message__fn_validateInlineKeyboard_3564-3576.inc"

#include "parts/history_view_message/history_view_message__fn_validateFromNameText_3578-3606.inc"

#include "parts/history_view_message/history_view_message__fn_updateBottomInfo_3608-3612.inc"

#include "parts/history_view_message/history_view_message__fn_itemDataChanged_3614-3623.inc"

#include "parts/history_view_message/history_view_message__fn_verticalRepaintRange_3625-3632.inc"

#include "parts/history_view_message/history_view_message__fn_refreshDataIdHook_3634-3648.inc"

#include "parts/history_view_message/history_view_message__fn_monospaceMaxWidth_3650-3654.inc"

#include "parts/history_view_message/history_view_message__fn_viewButtonHeight_3656-3658.inc"

#include "parts/history_view_message/history_view_message__fn_updateViewButtonExistence_3660-3677.inc"

#include "parts/history_view_message/history_view_message__fn_initLogEntryOriginal_3679-3686.inc"

#include "parts/history_view_message/history_view_message__fn_initPsa_3688-3695.inc"

#include "parts/history_view_message/history_view_message__fn_logEntryOriginal_3697-3702.inc"

#include "parts/history_view_message/history_view_message__fn_factcheckBlock_3704-3709.inc"

#include "parts/history_view_message/history_view_message__fn_toggleSelectionByHandlerClick_3711-3723.inc"

#include "parts/history_view_message/history_view_message__fn_allowTextSelectionByHandler_3725-3736.inc"

#include "parts/history_view_message/history_view_message__fn_hasFromName_3738-3782.inc"

#include "parts/history_view_message/history_view_message__fn_displayFromName_3784-3789.inc"

#include "parts/history_view_message/history_view_message__fn_displayForwardedFrom_3791-3811.inc"

#include "parts/history_view_message/history_view_message__fn_hasOutLayout_3813-3839.inc"

#include "parts/history_view_message/history_view_message__fn_drawBubble_3841-3854.inc"

#include "parts/history_view_message/history_view_message__fn_hasBubble_3856-3858.inc"

#include "parts/history_view_message/history_view_message__fn_displayedTopicButton_3860-3862.inc"

#include "parts/history_view_message/history_view_message__fn_unwrapped_3864-3875.inc"

#include "parts/history_view_message/history_view_message__fn_minWidthForMedia_3877-3908.inc"

#include "parts/history_view_message/history_view_message__fn_hasFastReply_3910-3920.inc"

#include "parts/history_view_message/history_view_message__fn_hasFastForward_3922-3936.inc"

#include "parts/history_view_message/history_view_message__fn_displayFastReply_3938-3952.inc"

#include "parts/history_view_message/history_view_message__fn_displayFastForward_3954-3958.inc"

#include "parts/history_view_message/history_view_message__fn_displayRightActionComments_3960-3967.inc"

#include "parts/history_view_message/history_view_message__fn_rightActionSize_3969-3988.inc"

#include "parts/history_view_message/history_view_message__fn_displayFastShare_3990-4010.inc"

#include "parts/history_view_message/history_view_message__fn_displayGoToOriginal_4012-4026.inc"

#include "parts/history_view_message/history_view_message__fn_drawRightAction_4028-4119.inc"

#include "parts/history_view_message/history_view_message__fn_rightActionLink_4121-4138.inc"

#include "parts/history_view_message/history_view_message__fn_ensureRightAction_4140-4146.inc"

#include "parts/history_view_message/history_view_message__fn_prepareRightActionLink_4148-4223.inc"

#include "parts/history_view_message/history_view_message__fn_fastReplyLink_4225-4247.inc"

#include "parts/history_view_message/history_view_message__fn_isPinnedContext_4249-4251.inc"

#include "parts/history_view_message/history_view_message__fn_updateMediaInBubbleState_4253-4330.inc"

#include "parts/history_view_message/history_view_message__fn_fromNameUpdated_4332-4369.inc"

#include "parts/history_view_message/history_view_message__fn_skipTextSelection_4371-4376.inc"

#include "parts/history_view_message/history_view_message__fn_unskipTextSelection_4378-4383.inc"

#include "parts/history_view_message/history_view_message__fn_innerGeometry_4385-4426.inc"

#include "parts/history_view_message/history_view_message__fn_countGeometry_4428-4485.inc"

#include "parts/history_view_message/history_view_message__fn_countMessageRounding_4487-4514.inc"

#include "parts/history_view_message/history_view_message__fn_countBubbleRounding_4516-4524.inc"

#include "parts/history_view_message/history_view_message__fn_countBubbleRounding_4526-4528.inc"

#include "parts/history_view_message/history_view_message__fn_resizeContentGetHeight_4530-4744.inc"

#include "parts/history_view_message/history_view_message__fn_needInfoDisplay_4746-4758.inc"

#include "parts/history_view_message/history_view_message__fn_invertMedia_4760-4762.inc"

#include "parts/history_view_message/history_view_message__fn_hasVisibleText_4764-4776.inc"

#include "parts/history_view_message/history_view_message__fn_visibleTextLength_4778-4780.inc"

#include "parts/history_view_message/history_view_message__fn_visibleMediaTextLength_4782-4787.inc"

#include "parts/history_view_message/history_view_message__fn_performCountCurrentSize_4789-4793.inc"

#include "parts/history_view_message/history_view_message__fn_refreshInfoSkipBlock_4795-4823.inc"

#include "parts/history_view_message/history_view_message__fn_displayedEditDate_4825-4834.inc"

#include "parts/history_view_message/history_view_message__fn_displayedEditBadge_4836-4843.inc"

#include "parts/history_view_message/history_view_message__fn_displayedEditBadge_4845-4852.inc"

} // namespace HistoryView
