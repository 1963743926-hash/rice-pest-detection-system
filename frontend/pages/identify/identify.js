// pages/identify/identify.js
const app = getApp();

Page({
  data: {
    imagePath: '',
    loading: false,
    result: null
  },

  chooseImage() {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        this.setData({ imagePath: res.tempFiles[0].tempFilePath, result: null });
      }
    });
  },

  async startIdentify() {
    if (!this.data.imagePath) {
      wx.showToast({ title: '请先选择图片', icon: 'none' });
      return;
    }

    this.setData({ loading: true });

    let result = null;  // 预先定义 result 变量

    try {
      // wx.uploadFile 需要包装成 Promise 才能 await
      const res = await new Promise((resolve, reject) => {
        wx.uploadFile({
          url: `${app.globalData.apiBaseUrl}/predict`,
          filePath: this.data.imagePath,
          name: 'image',
          success: (res) => {
            console.log('上传成功:', res);
            resolve(res);
          },
          fail: (err) => {
            console.error('上传失败:', err);
            reject(err);
          }
        });
      });

      console.log('上传响应:', res);

      if (!res.data) {
        throw new Error('服务器无响应');
      }

      const data = JSON.parse(res.data);
      console.log('解析后数据:', data);

      if (data.success && data.data) {
        result = { ...data.data };
        
        result.confidence_percent = (result.confidence * 100).toFixed(1) + '%';
        
        if (result.all_predictions && Array.isArray(result.all_predictions)) {
          result.all_predictions = result.all_predictions.map(item => ({
            ...item,
            confidence_percent: (item.confidence * 100).toFixed(1) + '%',
            confidence_width: (item.confidence * 100) + '%'
          }));
        }
        
        console.log('处理后结果:', result);
      } else {
        wx.showToast({ title: data.message || '识别失败', icon: 'none' });
      }
    } catch (e) {
      wx.showToast({ title: e.message || '请求失败', icon: 'none' });
      console.error('识别错误:', e);
    } finally {
      // 合并 setData，避免多次渲染导致闪屏
      this.setData({ 
        loading: false,
        result: result,
        imagePath: this.data.imagePath
      });
    }
  }
});
